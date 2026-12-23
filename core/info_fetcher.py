# core/info_fetcher.py
# URL에서 영상 정보(제목, 썸네일, 화질 목록 등)를 추출하는 파일

from dataclasses import dataclass

import yt_dlp
from PySide6.QtCore import QCoreApplication

from core.downloader import JS_CHALLENGE_OPTS, MP3_BITRATE_KBPS, open_ydl
from utils.file_utils import normalize_info_dict

translate = QCoreApplication.translate

# 화질 선택 창·플레이리스트 창이 함께 쓰는 고정 행의 포맷 문자열 (D074).
AUTO_FORMAT_ID   = "bestvideo+bestaudio/best"
# H.264 + AAC 우선. 없는 사이트는 뒤 후보로 내려가 받기는 한다 (D072).
COMPAT_FORMAT_ID = "bv*[vcodec^=avc1]+ba[acodec^=mp4a]/bv*[vcodec^=avc1]+ba/bv*+ba/b"
MP3_FORMAT_ID    = "bestaudio/best"
# 원본이 AAC(m4a) 면 재인코딩 없이 담긴다. 아니면 yt-dlp 가 AAC 로 변환 (D073).
M4A_FORMAT_ID    = "bestaudio[ext=m4a]/bestaudio/best"

# 해상도 행 라벨 앞에 붙이는 통칭 (D075)
_K_NAMES = {4320: "8K ", 2160: "4K "}


@dataclass
class FormatInfo:
    """선택 가능한 화질/형식 하나를 표현하는 데이터 클래스"""
    format_id   : str    # yt-dlp 내부 포맷 ID
    label       : str    # UI에 표시할 이름 (예: "1080p MP4")
    ext         : str    # 확장자 (mp4, webm, mp3 등)
    resolution  : str    # 해상도 문자열 (예: "1920x1080")
    filesize    : int    # 예상 파일 크기 (바이트, 0이면 알 수 없음)
    is_audio    : bool   # 오디오 전용 여부
    # 코덱·비트레이트 — yt-dlp raw dict 그대로 보관.
    # 정규화·생략 판정은 표시 단계(DownloadItemWidget) 에서 한다.
    # 통합 포맷("bestvideo+bestaudio/best") 처럼 선택 시점에 미확정인
    # 경우엔 모두 빈 값/0 으로 둔다 — 표시 헬퍼가 format_id 를 보고 "자동" 폴백.
    vcodec      : str   = ""   # 예: "avc1.640028", "vp09.00.40.08", "none"
    acodec      : str   = ""   # 예: "mp4a.40.2", "opus", "mp3"
    abr         : float = 0.0  # 오디오 비트레이트 (kbps)
    tbr         : float = 0.0  # total bitrate (kbps) — abr 미가용 시 폴백


@dataclass
class VideoInfo:
    """추출된 영상 전체 정보"""
    url         : str
    title       : str
    thumbnail   : str
    duration    : int               # 초 단위
    uploader    : str
    formats     : list[FormatInfo]  # 선택 가능한 포맷 목록
    # 썸네일 후보 URL 리스트 (화질 내림차순). thumbnail 은 이 리스트의 첫
    # 후보와 같다. 단일 URL 이 404(예: YouTube maxresdefault 없음)여도
    # 다음 후보로 폴백해 미리보기를 채우기 위함. 비어 있으면 [thumbnail].
    thumbnail_candidates: list[str] = None  # __post_init__ 에서 보정

    def __post_init__(self):
        if self.thumbnail_candidates is None:
            self.thumbnail_candidates = [self.thumbnail] if self.thumbnail else []


class InfoFetcher:
    """URL에서 영상 정보를 추출하는 클래스"""

    def fetch(self, url: str, cookies: dict | None = None) -> VideoInfo:
        """
        URL을 받아 VideoInfo 반환
        실패 시 예외 발생
        """
        ydl_opts = {
            "quiet"             : True,
            "no_warnings"       : True,
            "extract_flat"      : False,
            **JS_CHALLENGE_OPTS,
        }

        with open_ydl(ydl_opts, cookies or {}) as ydl:
            info = ydl.extract_info(url, download=False)

        # SoundCloud · macOS 등 일부 소스의 NFD 한글을 NFC 로 정규화.
        # 이 한 줄로 title · uploader · description · formats 내부 문자열까지
        # 재귀적으로 NFC 가 보장된다.
        info = normalize_info_dict(info)

        candidates = self._pick_thumbnail_candidates(info)

        return VideoInfo(
            url       = url,
            title     = info.get("title", translate("InfoFetcher", "제목 없음")),
            thumbnail = candidates[0] if candidates else "",
            duration  = info.get("duration", 0),
            uploader  = info.get("uploader", ""),
            formats   = self._parse_formats(info),
            thumbnail_candidates = candidates,
        )
    
    def _pick_thumbnail_candidates(self, info: dict) -> list[str]:
        """
        info dict 에서 썸네일 후보 URL 리스트를 화질 내림차순으로 만든다.

        yt-dlp 의 `info["thumbnail"]`(단일 best) 은 YouTube maxresdefault.jpg
        처럼 실제로는 404 인 URL 인 경우가 잦다. 단일 URL 하나만 쓰면 그 영상은
        미리보기가 영영 비게 되므로, 여러 후보를 화질 내림차순으로 넘겨
        ThumbnailWorker 가 성공할 때까지 폴백하도록 한다.

        구성 (앞이 우선):
            (a) `info["thumbnails"]` 리스트를 (preference, 면적) 내림차순
                정렬한 URL 들. yt-dlp 가 준 실제 후보라 가장 정확.
            (b) YouTube 인 경우 videoid 로 조립한 표준 URL
                (maxres→sd→hqdefault). hqdefault 는 모든 YouTube 영상에
                존재하므로 (a) 가 전부 실패해도 최후의 보루가 된다.
        중복 URL 은 순서를 지키며 제거한다.
        """
        # (a) yt-dlp thumbnails 리스트 — 화질 내림차순.
        #     정렬 키: preference → 면적 → .jpg 우선(.webp 는 Qt 미지원
        #     가능성) → 원래 인덱스. .webp 는 후순위로 밀어 QPixmap 이
        #     확실히 읽는 .jpg 를 먼저 시도한다.
        thumbnails = info.get("thumbnails") or []
        scored = []
        for idx, t in enumerate(thumbnails):
            if not isinstance(t, dict):
                continue
            url = t.get("url")
            if not isinstance(url, str) or not url.startswith(("http://", "https://")):
                continue
            preference = t.get("preference") or 0
            width      = t.get("width")  or 0
            height     = t.get("height") or 0
            is_jpg     = 0 if ".webp" in url.lower() else 1
            scored.append((preference, width * height, is_jpg, -idx, url))
        scored.sort(reverse=True)

        primary = [u for *_, u in scored]

        # info["thumbnail"] 단일값도 후보에 포함 (리스트에 없을 수 있음)
        single = info.get("thumbnail", "")
        if isinstance(single, str) and single.startswith(("http://", "https://")):
            primary.append(single)

        # (a) 는 과도한 순회를 막기 위해 상위 N 개만 취한다.
        primary = primary[:6]

        # (b) YouTube videoid 기반 표준 URL 폴백. hqdefault 는 모든
        #     YouTube 영상에 존재하는 최후의 보루라 반드시 뒤에 붙인다
        #     (상위 N 컷과 무관하게 항상 포함).
        fallback = []
        vid = info.get("id") if str(info.get("extractor_key", "")).lower().startswith("youtube") else None
        if isinstance(vid, str) and vid:
            for q in ("maxresdefault", "sddefault", "hqdefault"):
                fallback.append(f"https://i.ytimg.com/vi/{vid}/{q}.jpg")

        # 순서 유지 중복 제거.
        seen = set()
        deduped = []
        for u in primary + fallback:
            if u and u not in seen:
                seen.add(u)
                deduped.append(u)
        return deduped

    def _pick_best_audio(self, formats: list) -> tuple[str, float]:
        """
        formats 리스트에서 best audio-only 후보의 (acodec, abr) 을 고른다.

        선정 규칙:
        - vcodec == "none" 이고 acodec 이 유의미한 항목 중 abr 최댓값.
        - abr 이 없으면 tbr 로 폴백.
        - 후보가 없으면 ("", 0.0).

        이 결과는 비디오 포맷 행의 acodec/abr 자리에 박혀 사용자가
        `{video_id}+bestaudio/best` 로 선택했을 때 실제로 머지될 오디오의
        코덱·비트레이트를 메타 라벨에 미리 보여 주기 위함이다. yt-dlp 의
        bestaudio 선택 규칙과 100% 일치하지는 않지만 (드물게 컨테이너
        호환성으로 2 순위가 채택될 수 있음) 일반적 YouTube/SoundCloud
        시나리오에서는 진실에 가깝다.

        통합 포맷("bestvideo+bestaudio/best") 행에는 이 값을 박지 않는다 —
        해당 행은 사양상 "자동" 으로 표시되므로 vcodec/acodec/abr/tbr 모두
        빈 값/0 을 유지한다.
        """
        best: tuple[str, float, float] = ("", 0.0, 0.0)  # (acodec, abr, tbr)
        for f in formats:
            if f.get("vcodec", "none") != "none":
                continue
            acodec = (f.get("acodec") or "").strip()
            if not acodec or acodec == "none":
                continue
            abr = float(f.get("abr") or 0.0)
            tbr = float(f.get("tbr") or 0.0)
            # 비교 기준: abr 우선, 그다음 tbr.
            if abr > best[1] or (abr == best[1] and tbr > best[2]):
                best = (acodec, abr, tbr)

        return (best[0], best[1] if best[1] > 0 else best[2])

    @staticmethod
    def _predict(selector: str, formats: list) -> dict:
        """
        포맷 문자열로 yt-dlp 가 고를 형식의 해상도·코덱·크기 (FormatInfo 필드 이름).

        다운로드와 같은 선택기를 쓰므로 어림값이 아니다. 다만 받을 때 사이트가
        목록을 바꾸면 달라질 수 있어, 실제 값은 받는 동안 항목에 덮어쓴다.
        고를 수 없으면 {} — 표시만의 문제로 정보 추출을 실패시키지 않는다.
        """
        if not formats:
            return {}
        try:
            with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as ydl:
                # ctx 는 yt-dlp 2026.10.26 YoutubeDL.process_video_result 와 같다
                chosen = next(iter(ydl.build_format_selector(selector)({
                    "formats": formats,
                    "has_merged_format": any(
                        "none" not in (f.get("acodec"), f.get("vcodec")) for f in formats),
                    "incomplete_formats": (
                        all(f.get("vcodec") == "none" for f in formats)
                        or all(f.get("acodec") == "none" for f in formats)),
                })), None)
        except Exception:
            return {}
        if not chosen:
            return {}
        parts = chosen.get("requested_formats") or [chosen]
        video = next((f for f in parts if (f.get("vcodec") or "none") != "none"), {})
        audio = next((f for f in parts if (f.get("acodec") or "none") != "none"), {})
        sizes = [f.get("filesize") or f.get("filesize_approx") or 0 for f in parts]
        return {
            "resolution": f"{video.get('width') or 0}x{video['height']}" if video.get("height") else "",
            "filesize"  : int(sum(sizes)) if all(sizes) else 0,  # 하나라도 모르면 미확인
            "vcodec"    : video.get("vcodec") or "",
            "acodec"    : audio.get("acodec") or "",
            "abr"       : float(audio.get("abr") or 0.0),
        }

    def _parse_formats(self, info: dict) -> list[FormatInfo]:
        """
        yt-dlp가 반환한 포맷 목록을 FormatInfo 리스트로 정리
        화질 높은 순으로 정렬

        현재 정책: 비디오는 무조건 MP4 로 머지 (Downloader.merge_output_format).
        그래서 사용자에게 보이는 라벨도 yt-dlp 의 raw ext (webm/mp4) 가 아니라
        실제 결과 컨테이너인 "MP4" 로 통일한다. 라벨이 진실을 말하도록 하는
        것이 거짓 라벨(예: "1080p WEBM" 인데 파일은 .mp4)을 피하는 정공법.

        코덱·비트레이트 정보:
        - 최고 화질·최고 호환: _predict 가 미리 계산한 값. 못 구하면 빈 값/0.
        - 비디오 포맷 행: 해당 비디오 트랙의 vcodec + best audio 후보의 acodec/abr.
          머지 결과의 오디오 정보를 메타 라벨에 미리 보여 줘 사용자가 결과를
          예측할 수 있게 한다.
        - 오디오 전용 (MP3): acodec="mp3" + abr=MP3_BITRATE_KBPS.
          downloader.py 의 ffmpeg postprocessor 설정과 단일 출처 공유.
        """
        formats = info.get("formats", [])
        result  = []

        # 최고 화질·최고 호환 — yt-dlp 가 고를 형식을 미리 계산해 해상도·코덱·크기를
        # 채운다 (D076). 계산이 안 되면 빈 값 → 표시 단계가 "자동" 으로 적는다.
        for format_id, label in (
            (AUTO_FORMAT_ID, translate("InfoFetcher", "최고 화질 (자동 선택)")),
            (COMPAT_FORMAT_ID, translate("InfoFetcher", "최고 호환 (H.264 + AAC)")),
        ):
            result.append(FormatInfo(
                format_id=format_id, label=label, ext="mp4", is_audio=False,
                **{"resolution": "", "filesize": 0, **self._predict(format_id, formats)},
            ))

        # 비디오 행에 박을 best audio 정보 — 한 번만 스캔.
        best_acodec, best_abr = self._pick_best_audio(formats)

        # 영상 포맷 파싱 — 해상도 행은 고정 행 넷 뒤에 붙인다 (D075)
        video_rows = []
        video_formats = []
        for f in formats:
            if f.get("vcodec", "none") == "none":
                continue
            height = f.get("height")
            if not height:
                continue
            video_formats.append(f)

        # 높은 해상도 순 정렬 후 중복 해상도 제거. yt-dlp 목록은 나쁜 것→좋은 것 순이라
        # 뒤집어 두면 같은 높이에서 yt-dlp 가 가장 좋다고 본 형식이 남는다 (안정 정렬)
        seen_heights = set()
        for f in sorted(reversed(video_formats),  # noqa: C414 — reversed 를 빼면 같은 높이에서 나쁜 형식이 남는다
                        key=lambda x: x.get("height", 0),
                        reverse=True):
            height = f.get("height", 0)
            if height in seen_heights:
                continue
            seen_heights.add(height)

            width   = f.get("width", 0)
            size    = f.get("filesize") or f.get("filesize_approx") or 0
            format_id = f"{f['format_id']}+bestaudio/best"
            # 합칠 오디오·합친 크기는 받을 때와 같은 선택기로 (D076). 못 구하면 어림값
            merged = self._predict(format_id, formats)

            # 라벨의 ext 표기는 항상 "MP4" — 실제 머지 결과와 일치.
            # yt-dlp 의 raw ext (webm 등) 는 사용자에게 노출하지 않는다.
            # vcodec 은 그대로 raw 문자열로 보관 (표시 단계에서 정규화).
            # acodec/abr 은 _pick_best_audio 결과를 모든 비디오 행에 동일하게.
            video_rows.append(FormatInfo(
                format_id   = format_id,
                label       = f"{_K_NAMES.get(height, '')}{height}p MP4",
                ext         = "mp4",
                resolution  = f"{width}x{height}",
                filesize    = merged.get("filesize", size),
                is_audio    = False,
                vcodec      = f.get("vcodec", "") or "",
                acodec      = merged.get("acodec", best_acodec),
                abr         = merged.get("abr", best_abr),
                tbr         = f.get("tbr") or 0.0,
            ))

        # MP3 오디오 전용 옵션 추가 — 후처리로 MP3 인코딩.
        # abr 은 downloader.py 의 MP3_BITRATE_KBPS 와 단일 출처를 공유.
        # 한쪽만 바꾸면 다른 쪽이 거짓이 되므로 반드시 함께 갱신.
        result.append(FormatInfo(
            format_id   = MP3_FORMAT_ID,
            label       = translate("InfoFetcher", "MP3 오디오만"),
            ext         = "mp3",
            resolution  = translate("InfoFetcher", "오디오 전용"),
            filesize    = 0,
            is_audio    = True,
            vcodec      = "",
            acodec      = "mp3",
            abr         = float(MP3_BITRATE_KBPS),
            tbr         = 0.0,
        ))

        # M4A — 원본 AAC 를 그대로 담는다. 비트레이트는 m4a 원본이 있을 때만 안다.
        _, m4a_abr = self._pick_best_audio([f for f in formats if f.get("ext") == "m4a"])
        result.append(FormatInfo(
            format_id   = M4A_FORMAT_ID,
            label       = translate("InfoFetcher", "M4A 오디오 (원본 그대로)"),
            ext         = "m4a",
            resolution  = translate("InfoFetcher", "오디오 전용"),
            filesize    = 0,
            is_audio    = True,
            acodec      = "mp4a",
            abr         = m4a_abr,
        ))

        return result + video_rows
