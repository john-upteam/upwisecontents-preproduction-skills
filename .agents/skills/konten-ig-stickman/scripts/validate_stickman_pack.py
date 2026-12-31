"""Local validator for konten-ig-stickman pre-production packs (Mapper Catalog 1.1.0 + Director Styles)."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

MAX_FILE_BYTES: int = 4 * 1024 * 1024
MAX_DURATION_SEC: float = 600.0
MAX_B12_DURATION_SEC: float = 120.0
MIN_SCENE_DURATION_SEC: float = 1.5

V2_STYLES: frozenset[str] = frozenset({"B9", "B15"})
V2_REQUIRED_FILES: frozenset[str] = frozenset(
    {
        "brief.md",
        "voice.srt",
        "storyboard.json",
        "asset-manifest.json",
        "director.json",
        "characters.json",
        "scene-layout.json",
        "animation-timeline.json",
        "stroke-plan.json",
        "camera-plan.json",
        "audio-plan.json",
        "render-config.json",
    }
)
V2_OBJ_ID_RE = re.compile(r"^[a-z][a-z0-9-]{0,29}$")
HEX6_RE = re.compile(r"^[0-9a-fA-F]{6}$")
VD_ENVS: frozenset[str] = frozenset({"home", "office", "city"})
VD_BEATS: frozenset[str] = frozenset(
    {
        "none",
        "calendar",
        "trend",
        "pressure",
        "notification",
        "drain",
        "choice",
        "milestones",
        "checklist",
        "celebrate",
    }
)
VD_TRANSITIONS: frozenset[str] = frozenset({"cut", "page", "coin", "hold"})
VD_SOUNDS: frozenset[str] = frozenset({"tap", "tick", "coin", "swish", "down", "up"})
FORBIDDEN_V2_CONTENT_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"https?://", re.IGNORECASE),
    re.compile(r"(?:[A-Za-z]:\\|/(?:Users|home)/)"),
)

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SRT_TIME_RE = re.compile(
    r"^(\d{2}):(\d{2}):(\d{2}),(\d{3})\s+-->\s+(\d{2}):(\d{2}):(\d{2}),(\d{3})$"
)
SPEAKER_LABEL_RE = re.compile(r"^\s*(?:[A-Za-z][A-Za-z0-9_-]{1,24}:|\[[^\]]+\]:)")

FORBIDDEN_ZIP_FILENAMES: frozenset[str] = frozenset(
    {
        "catalog.json",
        "director-styles.json",
        "director.md",
        "panduan.md",
        "mapper-panduan.md",
        "prompt-agy.txt",
        "pratinjau.png",
    }
)

FORBIDDEN_ZIP_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".py",
        ".ps1",
        ".sh",
        ".bat",
        ".cmd",
        ".exe",
        ".dll",
        ".js",
        ".ts",
        ".png",
        ".jpg",
        ".jpeg",
        ".webp",
        ".mp3",
        ".wav",
        ".m4a",
        ".mp4",
        ".mov",
        ".avi",
        ".env",
        ".pem",
        ".key",
    }
)

FORBIDDEN_SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"(?i)bearer\s+[a-z0-9._-]{16,}"),
    re.compile(
        r"(?i)(api[_-]?key|access[_-]?token|secret)\s*[:=]\s*['\"]?[a-z0-9._-]{12,}"
    ),
    re.compile(
        r"https?://[^\s]+[?&](token|sig|signature|key|auth)=[^\s&]+", re.IGNORECASE
    ),
)


@dataclass
class SrtCue:
    """Single parsed SubRip cue."""

    cue_id: int
    start_sec: float
    end_sec: float
    text: str


@dataclass
class ValidationReport:
    """Structured validation result."""

    editorial_errors: list[str] = field(default_factory=list)
    mapper_errors: list[str] = field(default_factory=list)
    asset_errors: list[str] = field(default_factory=list)
    zip_errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    director_style: str | None = None
    unresolved_count: int = 0
    word_count: int = 0
    cue_count: int = 0
    scene_count: int = 0
    asset_count: int = 0

    @property
    def lolos_validasi_editorial_dan_mapper(self) -> bool:
        """Return True when editorial, mapper, asset, and ZIP checks all pass."""
        return (
            not self.editorial_errors
            and not self.mapper_errors
            and not self.asset_errors
            and not self.zip_errors
        )

    @property
    def siap_uji_importir_codex(self) -> bool:
        """Return True when validation passes and unresolved list is empty."""
        return self.lolos_validasi_editorial_dan_mapper and self.unresolved_count == 0


def _load_json_dict(path: Path) -> dict[str, object]:
    raw: object = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(raw, dict):
        raise ValueError(f"Expected JSON object in {path}")
    return {str(k): v for k, v in raw.items()}


def _to_seconds(h: str, m: str, s: str, ms: str) -> float:
    return round(int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0, 3)


def _has_max_3_decimals(val: float) -> bool:
    return abs(val - round(val, 3)) < 1e-9


def _check_single_line_no_pipe(text: str, field_name: str, max_len: int) -> list[str]:
    errs: list[str] = []
    if "\n" in text or "\r" in text:
        errs.append(f"{field_name} must be single-line.")
    if "|" in text:
        errs.append(f"{field_name} must not contain pipe '|': {text!r}.")
    if len(text) > max_len:
        errs.append(
            f"{field_name} exceeds max length {max_len} (got {len(text)}): {text!r}."
        )
    return errs


def _normalize_single_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def parse_srt(srt_path: Path, max_duration: float) -> tuple[list[SrtCue], list[str]]:
    """Parse and validate an SRT file."""
    errors: list[str] = []
    cues: list[SrtCue] = []
    content = srt_path.read_text(encoding="utf-8-sig").strip()
    if not content:
        return cues, ["SRT file is empty."]

    blocks = re.split(r"\r?\n\r?\n+", content)
    prev_end = -1.0
    for expected_idx, block in enumerate(blocks, start=1):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 3:
            errors.append(f"SRT block {expected_idx} has fewer than 3 lines.")
            continue
        if not lines[0].isdigit() or int(lines[0]) != expected_idx:
            errors.append(
                f"SRT index mismatch: expected {expected_idx}, got {lines[0]!r}."
            )
        time_match = SRT_TIME_RE.match(lines[1])
        if not time_match:
            errors.append(
                f"SRT cue {expected_idx} invalid timestamp: {lines[1]!r} "
                "(must use HH:MM:SS,mmm --> HH:MM:SS,mmm)."
            )
            continue
        start_sec = _to_seconds(*time_match.groups()[:4])
        end_sec = _to_seconds(*time_match.groups()[4:])
        if start_sec >= end_sec:
            errors.append(
                f"SRT cue {expected_idx}: start >= end ({start_sec} >= {end_sec})."
            )
        if start_sec < prev_end:
            errors.append(
                f"SRT cue {expected_idx}: overlaps previous cue ({start_sec} < {prev_end})."
            )
        if end_sec > max_duration + 0.001:
            errors.append(
                f"SRT cue {expected_idx}: end {end_sec}s exceeds duration {max_duration}s."
            )
        prev_end = end_sec

        text_lines = lines[2:]
        for tl in text_lines:
            if SPEAKER_LABEL_RE.match(tl):
                errors.append(
                    f"SRT cue {expected_idx} contains forbidden speaker label: {tl!r}."
                )
        cues.append(
            SrtCue(
                cue_id=expected_idx,
                start_sec=start_sec,
                end_sec=end_sec,
                text=_normalize_single_space(" ".join(text_lines)),
            )
        )
    return cues, errors


def extract_markdown_narration(md_text: str) -> tuple[str, list[str]]:
    """Extract ## Narasi section and verify no scene labels are embedded."""
    errs: list[str] = []
    match = re.search(
        r"^##\s+Narasi\s*\r?\n(.*?)(?=^##\s+|\Z)",
        md_text,
        flags=re.MULTILINE | re.DOTALL,
    )
    if not match:
        return "", ["Markdown missing '## Narasi' section."]
    body = match.group(1).strip()
    if re.search(r"\*\*\[[^\]]+\]\*\*|\[(?:Adegan|Scene)[^\]]*\]", body, re.IGNORECASE):
        errs.append("Markdown '## Narasi' must not contain scene labels.")
    return _normalize_single_space(body), errs


def load_catalog_maps(
    catalog_path: Path,
) -> tuple[
    dict[str, dict[str, object]],
    set[str],
    set[str],
    dict[str, dict[str, object]],
    dict[str, dict[str, object]],
]:
    """Load character, environment, camera, animation, and financial component maps."""
    cat = _load_json_dict(catalog_path)
    chars: dict[str, dict[str, object]] = {}
    raw_chars = cat.get("characters")
    if isinstance(raw_chars, list):
        for item in raw_chars:
            if isinstance(item, dict) and isinstance(item.get("alias"), str):
                chars[str(item["alias"])] = {str(k): v for k, v in item.items()}

    envs: set[str] = set()
    raw_envs = cat.get("environments")
    if isinstance(raw_envs, list):
        envs = {str(x) for x in raw_envs if isinstance(x, str)}

    cams: set[str] = set()
    raw_cams = cat.get("cameras")
    if isinstance(raw_cams, list):
        cams = {str(x) for x in raw_cams if isinstance(x, str)}

    anims: dict[str, dict[str, object]] = {}
    raw_anims = cat.get("animations")
    if isinstance(raw_anims, list):
        for item in raw_anims:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                anims[str(item["id"])] = {str(k): v for k, v in item.items()}

    fins: dict[str, dict[str, object]] = {}
    raw_fins = cat.get("financialComponents")
    if isinstance(raw_fins, list):
        for item in raw_fins:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                fins[str(item["id"])] = {str(k): v for k, v in item.items()}

    return chars, envs, cams, anims, fins


def load_director_styles(styles_path: Path) -> dict[str, str]:
    """Load valid DoorlessAI director style codes (A1-A10, B1-B15)."""
    data = _load_json_dict(styles_path)
    raw_styles = data.get("styles")
    if not isinstance(raw_styles, dict):
        raise ValueError(f"Expected 'styles' object in {styles_path}")
    return {
        str(code): str(name)
        for code, name in raw_styles.items()
        if isinstance(code, str) and isinstance(name, str)
    }


def verify_director_styles_catalog(styles_path: Path) -> list[str]:
    """Verify all 25 required DoorlessAI style codes (A1-A10, B1-B15) are present."""
    expected_codes = [f"A{i}" for i in range(1, 11)] + [f"B{i}" for i in range(1, 16)]
    if not styles_path.exists():
        return [f"Missing director-styles.json at {styles_path}"]
    styles = load_director_styles(styles_path)
    errors: list[str] = []
    for code in expected_codes:
        if code not in styles or not styles[code].strip():
            errors.append(f"Missing or empty director style code in catalog: {code}")
    return errors


def verify_all_voice_aliases(catalog_path: Path) -> list[str]:
    """Verify all three required character aliases resolve to exact voice IDs."""
    expected: dict[str, tuple[str, str]] = {
        "devlin": ("sampel", "2176094a92fc4008a0aa6e981dae3d2f"),
        "sari-dewi": ("sari-dewi", "8747b89fc93c4eada119e0fa6edb57cd"),
        "anya-geraldine": (
            "Putri - Soft & Friendly",
            "04f272957cc04779b67afd7a648e5783",
        ),
    }
    chars, _, _, _, _ = load_catalog_maps(catalog_path)
    errors: list[str] = []
    for alias, (exp_name, exp_id) in expected.items():
        entry = chars.get(alias)
        if entry is None:
            errors.append(f"Missing character alias in catalog.json: {alias}")
            continue
        got_name = entry.get("voiceName")
        got_id = entry.get("voiceId")
        if (got_name, got_id) != (exp_name, exp_id):
            errors.append(
                f"Voice mismatch for {alias}: expected ({exp_name}, {exp_id}), "
                f"got ({got_name!r}, {got_id!r})."
            )
    return errors


def validate_episode(
    episode_dir: Path,
    catalog_path: Path,
    zip_path: Path | None = None,
    director_styles_path: Path | None = None,
) -> ValidationReport:
    """Validate an episode directory and optional ZIP bundle against catalog.json 1.1.0 and director-styles.json."""
    report = ValidationReport()
    chars, envs, cams, anims, fins = load_catalog_maps(catalog_path)
    resolved_styles_path = (
        director_styles_path
        if director_styles_path is not None
        else catalog_path.parent / "director-styles.json"
    )
    director_styles: dict[str, str] = (
        load_director_styles(resolved_styles_path)
        if resolved_styles_path.exists()
        else {}
    )

    md_files = sorted(episode_dir.glob("konten-ig-stickman-*.md"))
    srt_files = sorted(episode_dir.glob("konten-ig-stickman-*.srt"))
    if len(md_files) != 1:
        report.editorial_errors.append(
            f"Expected exactly 1 Markdown file matching konten-ig-stickman-*.md, found {len(md_files)}."
        )
        return report
    if len(srt_files) != 1:
        report.editorial_errors.append(
            f"Expected exactly 1 SRT file matching konten-ig-stickman-*.srt, found {len(srt_files)}."
        )
        return report

    md_path = md_files[0]
    srt_path = srt_files[0]
    if md_path.stem != srt_path.stem:
        report.editorial_errors.append(
            f"Basename mismatch between MD ({md_path.stem}) and SRT ({srt_path.stem})."
        )
    slug = md_path.stem.removeprefix("konten-ig-stickman-")
    if not SLUG_RE.match(slug):
        report.editorial_errors.append(
            f"Invalid slug {slug!r}: must be lowercase ASCII letters, digits, and hyphens."
        )

    sb_path = episode_dir / "storyboard.json"
    mf_path = episode_dir / "asset-manifest.json"
    if not sb_path.exists():
        report.editorial_errors.append("Missing storyboard.json.")
        return report
    if not mf_path.exists():
        report.asset_errors.append("Missing asset-manifest.json.")
        return report

    sb = _load_json_dict(sb_path)
    mf = _load_json_dict(mf_path)

    # Top-level storyboard metadata
    if sb.get("schemaVersion") != "1.0.0":
        report.mapper_errors.append(
            f"storyboard.json schemaVersion must be '1.0.0', got {sb.get('schemaVersion')!r}."
        )
    if sb.get("episodeSlug") != slug:
        report.mapper_errors.append(
            f"storyboard.json episodeSlug {sb.get('episodeSlug')!r} != filename slug {slug!r}."
        )
    if sb.get("mode") != "plan-only":
        report.mapper_errors.append(
            f"storyboard.json mode must be 'plan-only', got {sb.get('mode')!r}."
        )
    if sb.get("fps") != 30:
        report.mapper_errors.append(f"Expected fps=30, got {sb.get('fps')!r}.")
    fmt = sb.get("format")
    if (
        not isinstance(fmt, dict)
        or fmt.get("width") != 1080
        or fmt.get("height") != 1920
        or fmt.get("aspectRatio") != "9:16"
    ):
        report.mapper_errors.append(
            "format must be {width: 1080, height: 1920, aspectRatio: '9:16'}."
        )

    dur_raw = sb.get("duration")
    if not isinstance(dur_raw, (int, float)) or dur_raw <= 0 or dur_raw > MAX_DURATION_SEC:
        report.mapper_errors.append(
            f"duration must be in (0, {MAX_DURATION_SEC}], got {dur_raw!r}."
        )
        duration = 60.0
    else:
        duration = float(dur_raw)

    cat_ver = sb.get("catalogVersion")
    supported_anim_versions = {"1.0.0", "1.1.0"}
    anim_ver = cat_ver.get("animations") if isinstance(cat_ver, dict) else None
    if not isinstance(anim_ver, str) or anim_ver not in supported_anim_versions:
        report.mapper_errors.append(
            f"catalogVersion.animations must be one of {sorted(supported_anim_versions)}, got {anim_ver!r}."
        )

    if sb.get("multiVoice") is not False:
        report.mapper_errors.append("multiVoice must be false (single narrator per episode).")

    # Optional DoorlessAI director style (omit for classic Remotion; never allow empty/null)
    if "director" in sb:
        raw_director = sb.get("director")
        if not isinstance(raw_director, dict) or set(raw_director.keys()) != {"style"}:
            report.mapper_errors.append(
                "storyboard.json 'director' must be an object with exact key {'style'} "
                "(omit 'director' completely for classic Remotion; do not use empty/null values)."
            )
        else:
            style_code = raw_director.get("style")
            if (
                not isinstance(style_code, str)
                or not style_code
                or style_code != style_code.strip()
                or style_code not in director_styles
            ):
                report.mapper_errors.append(
                    f"Invalid director.style {style_code!r}: must be a valid code from "
                    "director-styles.json (A1-A10, B1-B15)."
                )
            else:
                report.director_style = style_code
                if style_code == "B12" and duration > MAX_B12_DURATION_SEC:
                    report.mapper_errors.append(
                        f"Director style B12 (Parallax Animation) max duration is "
                        f"{int(MAX_B12_DURATION_SEC)}s, got {duration}s."
                    )

    # Narrator & cast sync
    narrator = sb.get("narrator")
    voice_name = sb.get("voiceName")
    voice_id = sb.get("voiceId")
    if not isinstance(narrator, str) or narrator not in chars:
        report.mapper_errors.append(f"Unknown narrator alias: {narrator!r}.")
    else:
        n_entry = chars[narrator]
        if voice_name != n_entry.get("voiceName") or voice_id != n_entry.get("voiceId"):
            report.mapper_errors.append(
                f"Narrator {narrator} voice metadata mismatch: expected "
                f"({n_entry.get('voiceName')}, {n_entry.get('voiceId')}), "
                f"got ({voice_name!r}, {voice_id!r})."
            )

    cast_aliases: set[str] = set()
    raw_cast = sb.get("cast")
    if not isinstance(raw_cast, list) or not raw_cast:
        report.mapper_errors.append("cast must be a non-empty list.")
    else:
        speakers_in_cast: list[str] = []
        for member in raw_cast:
            if not isinstance(member, dict):
                report.mapper_errors.append("Invalid non-object entry in cast.")
                continue
            alias = member.get("alias")
            if not isinstance(alias, str) or alias not in chars:
                report.mapper_errors.append(f"Unknown character alias in cast: {alias!r}.")
                continue
            cast_aliases.add(alias)
            c_ref = chars[alias]
            if (
                member.get("voiceName") != c_ref.get("voiceName")
                or member.get("voiceId") != c_ref.get("voiceId")
            ):
                report.mapper_errors.append(
                    f"Cast member {alias} voiceName/voiceId does not match catalog.json."
                )
            if member.get("speaks") is True:
                speakers_in_cast.append(alias)
        if speakers_in_cast != [narrator]:
            report.mapper_errors.append(
                f"Only narrator ({narrator!r}) may have speaks=true in cast; got {speakers_in_cast}."
            )

    # Markdown structure & SRT verbatim check
    md_text = md_path.read_text(encoding="utf-8-sig")
    if not md_text.lstrip().startswith("# "):
        report.editorial_errors.append("Markdown brief must start with '# ' title.")
    dur_int = int(duration) if duration.is_integer() else duration
    if not re.search(rf"^Target Durasi VO\s+{re.escape(str(dur_int))}\s+detik\s*$", md_text, re.MULTILINE):
        report.editorial_errors.append(
            f"Markdown must include line 'Target Durasi VO {dur_int} detik'."
        )
    for req_sec in ("## Narasi", "## Pemetaan Visual Brief", "## Caption Instagram", "## Sumber"):
        if not re.search(rf"^{re.escape(req_sec)}\s*$", md_text, re.MULTILINE):
            report.editorial_errors.append(f"Markdown missing required heading: {req_sec}")
    if re.search(r"^##\s+Mapping Visual\b", md_text, re.MULTILINE | re.IGNORECASE):
        report.editorial_errors.append(
            "Markdown must not include a second table/section named 'Mapping Visual'."
        )

    cues, srt_errors = parse_srt(srt_path, duration)
    report.editorial_errors.extend(srt_errors)
    report.cue_count = len(cues)

    if report.director_style == "B12" and cues:
        report.warnings.append(
            "Director style B12 (Parallax Animation) lazimnya tanpa ucapan; "
            "terdeteksi konflik dengan VO wajib (SRT tetap dipertahankan)."
        )
    elif report.director_style == "A10" and cues:
        report.warnings.append(
            "Director style A10 (Paper Stop Motion): periksa kesesuaian dengan "
            "arahan tanpa dialog (SRT tetap dipertahankan)."
        )

    srt_joined = _normalize_single_space(" ".join(c.text for c in cues))
    report.word_count = len(srt_joined.split()) if srt_joined else 0
    md_narration, md_nar_errs = extract_markdown_narration(md_text)
    report.editorial_errors.extend(md_nar_errs)
    if md_narration and md_narration != srt_joined:
        report.editorial_errors.append(
            "Markdown '## Narasi' does not match joined SRT text.\n"
            f"  MD : {md_narration}\n"
            f"  SRT: {srt_joined}"
        )

    # Storyboard cues vs SRT
    cue_map: dict[int, dict[str, object]] = {}
    raw_cues = sb.get("cues")
    if not isinstance(raw_cues, list) or len(raw_cues) != len(cues):
        report.mapper_errors.append(
            f"storyboard.json cues count does not match SRT ({len(cues)})."
        )
    else:
        for srt_c, jc in zip(cues, raw_cues, strict=True):
            if not isinstance(jc, dict):
                report.mapper_errors.append("Invalid non-object cue entry.")
                continue
            cid = jc.get("cueId")
            st = jc.get("start")
            en = jc.get("end")
            spk = jc.get("speaker")
            txt = jc.get("text")
            if cid != srt_c.cue_id:
                report.mapper_errors.append(f"Cue ID mismatch: expected {srt_c.cue_id}, got {cid!r}.")
            if not isinstance(st, (int, float)) or not isinstance(en, (int, float)):
                report.mapper_errors.append(f"Cue {cid} start/end must be numeric.")
            else:
                if not _has_max_3_decimals(float(st)) or not _has_max_3_decimals(float(en)):
                    report.mapper_errors.append(f"Cue {cid} start/end exceeds 3 decimals.")
                if abs(float(st) - srt_c.start_sec) > 0.002 or abs(float(en) - srt_c.end_sec) > 0.002:
                    report.mapper_errors.append(
                        f"Cue {cid} timing ({st}..{en}) does not match SRT ({srt_c.start_sec}..{srt_c.end_sec})."
                    )
            if spk != narrator:
                report.mapper_errors.append(
                    f"Cue {cid} speaker {spk!r} != narrator {narrator!r}."
                )
            if not isinstance(txt, str) or _normalize_single_space(txt) != srt_c.text:
                report.mapper_errors.append(f"Cue {cid} text does not match SRT.")
            if isinstance(cid, int):
                cue_map[cid] = {str(k): v for k, v in jc.items()}

    # Validate asset-manifest.json
    if mf.get("schemaVersion") != "1.0.0":
        report.asset_errors.append("asset-manifest.json schemaVersion must be '1.0.0'.")
    if mf.get("episodeSlug") != slug:
        report.asset_errors.append("asset-manifest.json episodeSlug mismatch.")
    if mf.get("mode") != "plan-only":
        report.asset_errors.append("asset-manifest.json mode must be 'plan-only'.")

    manifest_by_id: dict[str, dict[str, object]] = {}
    raw_assets = mf.get("assets")
    if not isinstance(raw_assets, list) or not raw_assets:
        report.asset_errors.append("asset-manifest.json 'assets' must be a non-empty list.")
    else:
        report.asset_count = len(raw_assets)
        for asset in raw_assets:
            if not isinstance(asset, dict):
                report.asset_errors.append("Invalid non-object entry in asset-manifest.json.")
                continue
            aid = asset.get("id")
            if not isinstance(aid, str) or not aid:
                report.asset_errors.append("Asset missing string 'id'.")
                continue
            if aid in manifest_by_id:
                report.asset_errors.append(f"Duplicate asset id in asset-manifest.json: {aid}")
                continue
            manifest_by_id[aid] = {str(k): v for k, v in asset.items()}
            if asset.get("category") != "code_graphic":
                report.asset_errors.append(
                    f"Asset {aid} category must be 'code_graphic', got {asset.get('category')!r}."
                )
            if asset.get("relativePath") is not None:
                report.asset_errors.append(
                    f"Asset {aid} relativePath must be null for code_graphic."
                )
            if asset.get("availability") != "available":
                report.asset_errors.append(
                    f"Asset {aid} availability must be 'available' for code_graphic."
                )
            cat_id = asset.get("catalogId")
            if not isinstance(cat_id, str) or cat_id not in anims:
                report.asset_errors.append(
                    f"Asset {aid} has invalid catalogId {cat_id!r} (not in catalog.json ST01..ST26)."
                )

    # Validate scenes
    raw_scenes = sb.get("scenes")
    scene_to_assets: dict[str, set[str]] = {}
    scene_to_st: dict[str, str] = {}
    if not isinstance(raw_scenes, list) or not raw_scenes:
        report.mapper_errors.append("storyboard.json 'scenes' must be a non-empty list.")
    else:
        report.scene_count = len(raw_scenes)
        prev_end = 0.0
        for idx, sc in enumerate(raw_scenes, start=1):
            if not isinstance(sc, dict):
                report.mapper_errors.append(f"Scene #{idx} is not an object.")
                continue
            exp_sc_id = f"scene-{idx:02d}"
            sc_id = sc.get("id")
            if sc_id != exp_sc_id:
                report.mapper_errors.append(f"Scene #{idx} id must be {exp_sc_id!r}, got {sc_id!r}.")
            sc_label = str(sc_id)

            st = sc.get("start")
            en = sc.get("end")
            if not isinstance(st, (int, float)) or not isinstance(en, (int, float)):
                report.mapper_errors.append(f"{sc_label}: start/end must be numeric.")
                continue
            st_f, en_f = float(st), float(en)
            if abs(st_f - prev_end) > 0.001:
                report.mapper_errors.append(
                    f"{sc_label}: gap or overlap with previous scene (expected start {prev_end}, got {st_f})."
                )
            if en_f - st_f < MIN_SCENE_DURATION_SEC - 1e-6:
                report.mapper_errors.append(
                    f"{sc_label}: duration {en_f - st_f:.2f}s < minimum {MIN_SCENE_DURATION_SEC}s."
                )
            prev_end = en_f

            # Overlapping cues check
            expected_cues = [
                c.cue_id
                for c in cues
                if c.end_sec > st_f + 1e-6 and c.start_sec < en_f - 1e-6
            ]
            sc_cues = sc.get("cueIds")
            if not isinstance(sc_cues, list) or sc_cues != expected_cues:
                report.mapper_errors.append(
                    f"{sc_label}: cueIds {sc_cues!r} must match overlapping cues {expected_cues!r}."
                )

            # Environment & camera
            setting = sc.get("setting")
            if not isinstance(setting, dict) or setting.get("environmentId") not in envs:
                report.mapper_errors.append(
                    f"{sc_label}: invalid setting.environmentId {setting!r}."
                )
            camera = sc.get("camera")
            if not isinstance(camera, dict) or camera.get("movement") not in cams:
                report.mapper_errors.append(
                    f"{sc_label}: invalid camera.movement {camera!r}."
                )

            # Overlay
            overlay = sc.get("overlay")
            if not isinstance(overlay, dict):
                report.mapper_errors.append(f"{sc_label}: missing overlay object.")
            else:
                for key, limit in (
                    ("tag", 18),
                    ("title", 22),
                    ("subtitle", 22),
                    ("onScreenText", 100),
                ):
                    val = overlay.get(key)
                    if not isinstance(val, str) or not val.strip():
                        report.mapper_errors.append(f"{sc_label}: overlay.{key} must be non-empty string.")
                    else:
                        report.mapper_errors.extend(
                            _check_single_line_no_pipe(val, f"{sc_label}.overlay.{key}", limit)
                        )

            # Actions (strictly 1 action per scene)
            actions = sc.get("actions")
            if not isinstance(actions, list) or len(actions) != 1 or not isinstance(actions[0], dict):
                report.mapper_errors.append(f"{sc_label}: must contain exactly 1 action.")
                continue
            act = actions[0]
            comp_id = act.get("componentId")
            if not isinstance(comp_id, str) or comp_id not in anims:
                report.mapper_errors.append(
                    f"{sc_label}: invalid action componentId {comp_id!r} (not in catalog.json ST01..ST26)."
                )
                continue
            anim = anims[comp_id]
            if anim.get("since") == "1.1.0" and anim_ver == "1.0.0":
                report.mapper_errors.append(
                    f"{sc_label}: {comp_id} requires catalogVersion.animations='1.1.0', got '1.0.0'."
                )
            scene_to_st[sc_label] = comp_id

            # visibleCharacters vs actors count
            vis = sc.get("visibleCharacters")
            req_actors = int(anim["actors"]) if isinstance(anim.get("actors"), int) else 1
            if (
                not isinstance(vis, list)
                or len(vis) != req_actors
                or len(set(vis)) != len(vis)
                or any(not isinstance(c, str) or c not in chars for c in vis)
            ):
                report.mapper_errors.append(
                    f"{sc_label} ({comp_id}): visibleCharacters {vis!r} must contain "
                    f"{req_actors} distinct valid character alias(es)."
                )
            else:
                for c in vis:
                    if c not in cast_aliases:
                        report.mapper_errors.append(
                            f"{sc_label}: visible character {c!r} missing from cast."
                        )
                if act.get("character") != vis[0]:
                    report.mapper_errors.append(
                        f"{sc_label}: actions[0].character {act.get('character')!r} "
                        f"must equal visibleCharacters[0] ({vis[0]!r})."
                    )

            # financialComponent strict mapped match
            fin_comp = sc.get("financialComponent")
            exp_fin_id = str(anim.get("financialId", ""))
            exp_fin = fins.get(exp_fin_id)
            if not isinstance(fin_comp, dict) or exp_fin is None:
                report.mapper_errors.append(f"{sc_label}: invalid financialComponent.")
            else:
                fc_id = fin_comp.get("id")
                fc_name = fin_comp.get("name")
                fc_fmt = fin_comp.get("format")
                chosen_fin = fins.get(str(fc_id)) if isinstance(fc_id, str) else None
                if chosen_fin is None or chosen_fin.get("status") != "mapped":
                    report.mapper_errors.append(
                        f"{sc_label}: financialComponent id {fc_id!r} is not a 'mapped' component in catalog.json."
                    )
                elif (
                    fc_id != exp_fin_id
                    or fc_name != exp_fin.get("name")
                    or fc_fmt != exp_fin.get("format")
                ):
                    report.mapper_errors.append(
                        f"{sc_label} ({comp_id}): financialComponent {fin_comp!r} must match "
                        f"({exp_fin_id}, {exp_fin.get('name')}, {exp_fin.get('format')})."
                    )

            # Labels validation
            labels = act.get("labels")
            req_labels = int(anim["labels"]) if isinstance(anim.get("labels"), int) else 0
            raw_limits = anim.get("labelLimits")
            limits = [int(x) for x in raw_limits if isinstance(x, int)] if isinstance(raw_limits, list) else []
            if not isinstance(labels, list) or len(labels) != req_labels:
                report.mapper_errors.append(
                    f"{sc_label} ({comp_id}): expected {req_labels} labels, got {labels!r}."
                )
            else:
                for i, lbl in enumerate(labels):
                    if not isinstance(lbl, str) or not lbl.strip():
                        report.mapper_errors.append(f"{sc_label}: label[{i}] must be non-empty string.")
                    elif i < len(limits):
                        report.mapper_errors.extend(
                            _check_single_line_no_pipe(lbl, f"{sc_label}.labels[{i}]", limits[i])
                        )

            # Values validation
            values = act.get("values")
            req_values = int(anim["values"]) if isinstance(anim.get("values"), int) else 0
            if not isinstance(values, list) or len(values) != req_values:
                report.mapper_errors.append(
                    f"{sc_label} ({comp_id}): expected {req_values} values, got {values!r}."
                )
            elif req_values > 0:
                if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in values):
                    report.mapper_errors.append(f"{sc_label} ({comp_id}): all values must be numeric.")
                elif comp_id == "ST11":
                    if (
                        not isinstance(values[0], int)
                        or not isinstance(values[1], int)
                        or not (1 <= values[0] < values[1] <= 99)
                    ):
                        report.mapper_errors.append(
                            f"{sc_label} (ST11): values must be 2 ascending integers in 1..99, got {values!r}."
                        )
                elif comp_id == "ST16":
                    for vi, v in enumerate(values):
                        if float(v) < 0 or len(str(v)) > 6:
                            report.mapper_errors.append(
                                f"{sc_label} (ST16): value[{vi}]={v!r} must be non-negative and <= 6 chars."
                            )

            # cueId, triggerWord (exact 1 occurrence), timeOffsetSec (inside cue AND scene)
            act_cid = act.get("cueId")
            trig = act.get("triggerWord")
            toff = act.get("timeOffsetSec")
            if not isinstance(act_cid, int) or (isinstance(sc_cues, list) and act_cid not in sc_cues):
                report.mapper_errors.append(
                    f"{sc_label}: actions[0].cueId {act_cid!r} must be in scene.cueIds {sc_cues!r}."
                )
            elif act_cid in cue_map:
                c_obj = cue_map[act_cid]
                c_text = str(c_obj.get("text", ""))
                c_start = float(c_obj["start"]) if isinstance(c_obj.get("start"), (int, float)) else 0.0
                c_end = float(c_obj["end"]) if isinstance(c_obj.get("end"), (int, float)) else 0.0
                if not isinstance(trig, str) or not trig.strip():
                    report.mapper_errors.append(f"{sc_label}: triggerWord must be non-empty string.")
                else:
                    occ = len(re.findall(re.escape(trig), c_text, flags=re.IGNORECASE))
                    if occ != 1:
                        report.mapper_errors.append(
                            f"{sc_label}: triggerWord {trig!r} must appear exactly once in cue {act_cid} "
                            f"(found {occ} in {c_text!r})."
                        )
                if not isinstance(toff, (int, float)) or not _has_max_3_decimals(float(toff)):
                    report.mapper_errors.append(
                        f"{sc_label}: timeOffsetSec must be numeric with <= 3 decimals, got {toff!r}."
                    )
                else:
                    tf = float(toff)
                    if not (c_start - 1e-6 <= tf <= c_end + 1e-6) or not (st_f - 1e-6 <= tf <= en_f + 1e-6):
                        report.mapper_errors.append(
                            f"{sc_label}: timeOffsetSec {tf} must be inside both cue "
                            f"[{c_start}, {c_end}] and scene [{st_f}, {en_f}]."
                        )

            # Props & concrete startAction check (required when director style is active)
            props = sc.get("props")
            if props is not None and (
                not isinstance(props, list)
                or any(not isinstance(p, str) for p in props)
            ):
                report.mapper_errors.append(
                    f"{sc_label}: props must be a list of strings, got {props!r}."
                )
            if report.director_style is not None:
                start_action = act.get("startAction")
                if not isinstance(start_action, str) or not start_action.strip():
                    report.mapper_errors.append(
                        f"{sc_label}: actions[0].startAction must be a concrete non-empty string "
                        f"when director.style ({report.director_style}) is set."
                    )

            # assetRefs
            refs = sc.get("assetRefs")
            if not isinstance(refs, list) or not refs:
                report.asset_errors.append(f"{sc_label}: assetRefs must be a non-empty list.")
            else:
                scene_to_assets[sc_label] = set()
                for ref in refs:
                    if not isinstance(ref, str) or ref not in manifest_by_id:
                        report.asset_errors.append(
                            f"{sc_label}: references missing/unregistered assetRef {ref!r}."
                        )
                    else:
                        scene_to_assets[sc_label].add(ref)
                        if manifest_by_id[ref].get("catalogId") != comp_id:
                            report.asset_errors.append(
                                f"{sc_label}: asset {ref} catalogId "
                                f"{manifest_by_id[ref].get('catalogId')!r} != scene action {comp_id!r}."
                            )

        if abs(prev_end - duration) > 0.001:
            report.mapper_errors.append(
                f"Scenes end at {prev_end}s, expected duration {duration}s."
            )

    # Bidirectional assetRefs <-> reusedInScenes check
    for aid, asset in manifest_by_id.items():
        reused = asset.get("reusedInScenes")
        reused_set = set(reused) if isinstance(reused, list) else set()
        expected_scenes = {sc for sc, refs in scene_to_assets.items() if aid in refs}
        if reused_set != expected_scenes:
            report.asset_errors.append(
                f"Asset {aid} reusedInScenes {sorted(reused_set)} != scenes referencing it {sorted(expected_scenes)}."
            )

    unresolved = sb.get("unresolved")
    if isinstance(unresolved, list):
        report.unresolved_count = len(unresolved)

    # Optional visualDirection validation for Stickman Mapper 1.1.0 (ST01-ST26)
    if "visualDirection" in sb:
        vd = sb.get("visualDirection")
        if not isinstance(vd, dict):
            report.mapper_errors.append("storyboard.json visualDirection must be an object.")
        else:
            if vd.get("version") != 1:
                report.mapper_errors.append(
                    f"visualDirection.version must be 1, got {vd.get('version')!r}."
                )
            if vd.get("style") != "Stickman Mapper 1.1.0":
                report.mapper_errors.append(
                    f"visualDirection.style must be 'Stickman Mapper 1.1.0', got {vd.get('style')!r}."
                )
            vd_audio = vd.get("audio")
            if not isinstance(vd_audio, str) or not vd_audio.strip():
                report.mapper_errors.append("visualDirection.audio must be a non-empty string ('none' or local asset name).")
            vd_scenes = vd.get("scenes")
            if not isinstance(vd_scenes, list) or not isinstance(raw_scenes, list) or len(vd_scenes) != len(raw_scenes):
                report.mapper_errors.append(
                    "visualDirection.scenes must have 1 entry per storyboard scene in exact order."
                )
            else:
                for sc_obj, vds in zip(raw_scenes, vd_scenes, strict=True):
                    if not isinstance(sc_obj, dict) or not isinstance(vds, dict):
                        report.mapper_errors.append("visualDirection.scenes contains invalid non-object entry.")
                        continue
                    exp_sid = sc_obj.get("id")
                    exp_comp = scene_to_st.get(str(exp_sid))
                    if vds.get("scene") != exp_sid:
                        report.mapper_errors.append(
                            f"visualDirection scene {vds.get('scene')!r} != {exp_sid!r}."
                        )
                    if vds.get("component") != exp_comp:
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}.component {vds.get('component')!r} != {exp_comp!r}."
                        )
                    if vds.get("environment") not in VD_ENVS:
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}.environment must be home|office|city, got {vds.get('environment')!r}."
                        )
                    v_zoom = vds.get("zoom")
                    if not _is_num(v_zoom) or not (1.0 - 1e-6 <= float(v_zoom) <= 1.11 + 1e-6):
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}.zoom must be in [1.00, 1.11], got {v_zoom!r}."
                        )
                    if vds.get("beat") not in VD_BEATS:
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}.beat invalid: {vds.get('beat')!r}."
                        )
                    if vds.get("transition") not in VD_TRANSITIONS:
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}.transition invalid: {vds.get('transition')!r}."
                        )
                    sc_cue_ids = sc_obj.get("cueIds")
                    if not isinstance(sc_cue_ids, list) or len(sc_cue_ids) != 1:
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}: expected exactly 1 cue per scene for fx sync, got {sc_cue_ids!r}."
                        )
                        cue_words: list[str] = []
                    else:
                        c_txt = str(cue_map.get(int(sc_cue_ids[0]), {}).get("text", ""))
                        cue_words = [w.lower() for w in re.findall(r"[0-9A-Za-zÀ-ÿ-]+", c_txt)]
                    fx_list = vds.get("fx")
                    if not isinstance(fx_list, list) or len(fx_list) > 4:
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}.fx must be a list of 0..4 items."
                        )
                    else:
                        for fxi, fx_item in enumerate(fx_list):
                            if not isinstance(fx_item, dict):
                                report.mapper_errors.append(f"visualDirection.{exp_sid}.fx[{fxi}] non-object.")
                                continue
                            fw = fx_item.get("word")
                            fs = fx_item.get("sound")
                            if fs not in VD_SOUNDS:
                                report.mapper_errors.append(
                                    f"visualDirection.{exp_sid}.fx[{fxi}].sound invalid: {fs!r}."
                                )
                            if not isinstance(fw, str) or not fw.strip() or any(ch.isspace() for ch in fw):
                                report.mapper_errors.append(
                                    f"visualDirection.{exp_sid}.fx[{fxi}].word must be a single word without spaces: {fw!r}."
                                )
                            elif cue_words:
                                norm_fw = re.sub(r"[^0-9A-Za-zÀ-ÿ-]", "", fw).lower()
                                matches = sum(1 for cw in cue_words if cw == norm_fw)
                                if matches != 1:
                                    report.mapper_errors.append(
                                        f"visualDirection.{exp_sid}.fx[{fxi}].word {fw!r} must appear exactly once in cue "
                                        f"(found {matches})."
                                    )

    # ZIP validation
    if zip_path is not None:
        if not zip_path.exists():
            report.zip_errors.append(f"ZIP file not found: {zip_path}")
        else:
            with zipfile.ZipFile(zip_path, "r") as zf:
                infos = zf.infolist()
                names = [i.filename for i in infos]
                for req in (
                    f"{md_path.stem}.md",
                    f"{srt_path.stem}.srt",
                    "storyboard.json",
                    "asset-manifest.json",
                ):
                    if req not in names:
                        report.zip_errors.append(f"ZIP missing required file: {req}")
                for info in infos:
                    fname = info.filename
                    if "/" in fname or "\\" in fname:
                        report.zip_errors.append(f"ZIP must be flat root (no subfolders): {fname}")
                    if info.file_size > MAX_FILE_BYTES:
                        report.zip_errors.append(
                            f"ZIP file {fname} exceeds 4 MiB ({info.file_size} bytes)."
                        )
                    if Path(fname).name.lower() in FORBIDDEN_ZIP_FILENAMES:
                        report.zip_errors.append(
                            f"ZIP contains forbidden guide/catalog/preview file: {fname}"
                        )
                    ext = Path(fname).suffix.lower()
                    if ext in FORBIDDEN_ZIP_EXTENSIONS:
                        report.zip_errors.append(f"ZIP contains forbidden file type: {fname}")
                    if ext in {".md", ".srt", ".json", ".txt"}:
                        data = zf.read(fname).decode("utf-8", errors="replace")
                        for pat in FORBIDDEN_SECRET_PATTERNS:
                            if pat.search(data):
                                report.zip_errors.append(
                                    f"ZIP file {fname} matches forbidden secret/tokenized URL pattern."
                                )

    return report


def _load_json_any(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _is_num(val: object) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def _check_v2_point(pt: object, label: str, errs: list[str]) -> tuple[float, float] | None:
    if not isinstance(pt, list) or len(pt) != 2 or not _is_num(pt[0]) or not _is_num(pt[1]):
        errs.append(f"{label} must be [x, y] numeric pair, got {pt!r}.")
        return None
    x, y = float(pt[0]), float(pt[1])
    if not (22 <= x <= 518) or not (80 <= y <= 738):
        errs.append(f"{label} out of logical bounds x in [22,518], y in [80,738]: [{x}, {y}].")
    return (x, y)


def _resolve_v2_time(
    at_val: object,
    offset_val: object,
    trigger_rel: float,
    label: str,
    errs: list[str],
) -> float | None:
    if at_val == "trigger":
        base = trigger_rel
    elif _is_num(at_val):
        base = float(at_val)
    else:
        errs.append(f"{label}.at must be numeric or 'trigger', got {at_val!r}.")
        return None
    off = 0.0
    if offset_val is not None:
        if not _is_num(offset_val) or not (-5.0 <= float(offset_val) <= 5.0):
            errs.append(f"{label}.offset must be in [-5, 5], got {offset_val!r}.")
            return None
        off = float(offset_val)
    return base + off


def validate_v2_episode(
    episode_dir: Path,
    catalog_path: Path,
    zip_path: Path | None = None,
) -> ValidationReport:
    """Validate an AGY Preproduction 2.0.0 episode (12 data files, B9 or B15)."""
    report = ValidationReport()
    chars, envs, cams, anims, fins = load_catalog_maps(catalog_path)

    # 1. Exact 12 required files in episode_dir
    missing_files = sorted(f for f in V2_REQUIRED_FILES if not (episode_dir / f).exists())
    if missing_files:
        for mf_name in missing_files:
            report.editorial_errors.append(f"v2 missing required file: {mf_name}")
        return report

    # Check forbidden URLs / local paths / secrets in all 12 files
    for fname in sorted(V2_REQUIRED_FILES):
        fpath = episode_dir / fname
        if fpath.stat().st_size > MAX_FILE_BYTES:
            report.zip_errors.append(f"{fname} exceeds 4 MiB.")
        text = fpath.read_text(encoding="utf-8-sig")
        for pat in (*FORBIDDEN_SECRET_PATTERNS, *FORBIDDEN_V2_CONTENT_PATTERNS):
            if pat.search(text):
                report.editorial_errors.append(
                    f"v2 file {fname} contains forbidden URL, local path, or secret pattern."
                )

    sb = _load_json_dict(episode_dir / "storyboard.json")
    mf = _load_json_dict(episode_dir / "asset-manifest.json")
    director = _load_json_dict(episode_dir / "director.json")
    render_cfg = _load_json_dict(episode_dir / "render-config.json")
    audio_plan = _load_json_dict(episode_dir / "audio-plan.json")
    characters_raw = _load_json_any(episode_dir / "characters.json")
    layout_raw = _load_json_any(episode_dir / "scene-layout.json")
    timeline_raw = _load_json_any(episode_dir / "animation-timeline.json")
    stroke_raw = _load_json_any(episode_dir / "stroke-plan.json")
    camera_raw = _load_json_any(episode_dir / "camera-plan.json")

    # 2. Validate storyboard.json + director.json
    slug = sb.get("episodeSlug")
    if not isinstance(slug, str) or not SLUG_RE.match(slug):
        report.mapper_errors.append(f"Invalid episodeSlug in storyboard.json: {slug!r}.")
        slug = ""
    if sb.get("schemaVersion") != "1.0.0":
        report.mapper_errors.append("storyboard.json schemaVersion must be '1.0.0'.")
    if sb.get("mode") != "plan-only":
        report.mapper_errors.append("storyboard.json mode must be 'plan-only'.")
    cat_ver = sb.get("catalogVersion")
    if not isinstance(cat_ver, dict) or cat_ver.get("animations") != "1.1.0":
        report.mapper_errors.append("storyboard.json catalogVersion.animations must be '1.1.0'.")
    if sb.get("fps") != 30:
        report.mapper_errors.append("storyboard.json fps must be 30.")
    fmt = sb.get("format")
    if (
        not isinstance(fmt, dict)
        or fmt.get("width") != 1080
        or fmt.get("height") != 1920
        or fmt.get("aspectRatio") != "9:16"
    ):
        report.mapper_errors.append("storyboard.json format must be 1080x1920 (9:16).")
    if sb.get("multiVoice") is not False:
        report.mapper_errors.append("storyboard.json multiVoice must be false.")

    dur_raw = sb.get("duration")
    if not _is_num(dur_raw) or float(dur_raw) <= 0 or float(dur_raw) > MAX_DURATION_SEC:
        report.mapper_errors.append(f"duration must be in (0, 600], got {dur_raw!r}.")
        duration = 10.0
    else:
        duration = float(dur_raw)
        if abs(duration * 30.0 - round(duration * 30.0)) > 1e-6:
            report.mapper_errors.append(
                f"duration {duration}s must be an integer number of 30fps frames."
            )

    sb_dir = sb.get("director")
    style: str | None = None
    if not isinstance(sb_dir, dict) or set(sb_dir.keys()) != {"style"} or sb_dir.get("style") not in V2_STYLES:
        report.mapper_errors.append(
            f"v2 storyboard.json director.style must be 'B9' or 'B15', got {sb_dir!r}."
        )
    else:
        style = str(sb_dir["style"])
        report.director_style = style

    if director.get("version") != "2.0.0":
        report.mapper_errors.append(f"director.json version must be '2.0.0', got {director.get('version')!r}.")
    if director.get("episodeSlug") != slug:
        report.mapper_errors.append("director.json episodeSlug mismatch with storyboard.json.")
    if style is not None and director.get("style") != style:
        report.mapper_errors.append("director.json style mismatch with storyboard.json.")

    # Narrator & cast
    narrator = sb.get("narrator")
    if not isinstance(narrator, str) or narrator not in chars:
        report.mapper_errors.append(f"Unknown narrator alias: {narrator!r}.")
    else:
        n_ref = chars[narrator]
        if sb.get("voiceName") != n_ref.get("voiceName") or sb.get("voiceId") != n_ref.get("voiceId"):
            report.mapper_errors.append("Narrator voiceName/voiceId mismatch with catalog.json.")

    cast_aliases: set[str] = set()
    raw_cast = sb.get("cast")
    if not isinstance(raw_cast, list) or not raw_cast:
        report.mapper_errors.append("cast must be a non-empty list.")
    else:
        speakers: list[str] = []
        for member in raw_cast:
            if not isinstance(member, dict):
                report.mapper_errors.append("Invalid non-object entry in cast.")
                continue
            alias = member.get("alias")
            if not isinstance(alias, str) or alias not in chars:
                report.mapper_errors.append(f"Unknown cast alias: {alias!r}.")
                continue
            cast_aliases.add(alias)
            c_ref = chars[alias]
            if member.get("voiceName") != c_ref.get("voiceName") or member.get("voiceId") != c_ref.get("voiceId"):
                report.mapper_errors.append(f"Cast {alias} voiceName/voiceId mismatch.")
            if member.get("speaks") is True:
                speakers.append(alias)
        if speakers != [narrator]:
            report.mapper_errors.append(f"Only narrator ({narrator!r}) may have speaks=true; got {speakers}.")

    # 3. brief.md & voice.srt
    md_text = (episode_dir / "brief.md").read_text(encoding="utf-8-sig")
    if not md_text.lstrip().startswith("# "):
        report.editorial_errors.append("brief.md must start with '# ' title.")
    dur_int = int(duration) if duration.is_integer() else duration
    if not re.search(rf"^Target Durasi VO\s+{re.escape(str(dur_int))}\s+detik\s*$", md_text, re.MULTILINE):
        report.editorial_errors.append(f"brief.md missing 'Target Durasi VO {dur_int} detik'.")

    cues, srt_errors = parse_srt(episode_dir / "voice.srt", duration)
    report.editorial_errors.extend(srt_errors)
    report.cue_count = len(cues)
    srt_joined = _normalize_single_space(" ".join(c.text for c in cues))
    report.word_count = len(srt_joined.split()) if srt_joined else 0
    md_narration, md_nar_errs = extract_markdown_narration(md_text)
    report.editorial_errors.extend(md_nar_errs)
    if md_narration and md_narration != srt_joined:
        report.editorial_errors.append("brief.md '## Narasi' does not match joined voice.srt text.")

    cue_map: dict[int, dict[str, object]] = {}
    raw_cues = sb.get("cues")
    if not isinstance(raw_cues, list) or len(raw_cues) != len(cues):
        report.mapper_errors.append(f"storyboard.json cues count != voice.srt ({len(cues)}).")
    else:
        for srt_c, jc in zip(cues, raw_cues, strict=True):
            if not isinstance(jc, dict):
                report.mapper_errors.append("Invalid cue object.")
                continue
            cid = jc.get("cueId")
            st_c, en_c = jc.get("start"), jc.get("end")
            if cid != srt_c.cue_id:
                report.mapper_errors.append(f"Cue ID mismatch: {cid!r} != {srt_c.cue_id}.")
            if not _is_num(st_c) or not _is_num(en_c):
                report.mapper_errors.append(f"Cue {cid} start/end must be numeric.")
            elif abs(float(st_c) - srt_c.start_sec) > 0.002 or abs(float(en_c) - srt_c.end_sec) > 0.002:
                report.mapper_errors.append(f"Cue {cid} timing mismatch with voice.srt.")
            if jc.get("speaker") != narrator:
                report.mapper_errors.append(f"Cue {cid} speaker != narrator.")
            if not isinstance(jc.get("text"), str) or _normalize_single_space(str(jc.get("text"))) != srt_c.text:
                report.mapper_errors.append(f"Cue {cid} text mismatch with voice.srt.")
            if isinstance(cid, int):
                cue_map[cid] = {str(k): v for k, v in jc.items()}

    # 4. asset-manifest.json
    if mf.get("schemaVersion") != "1.0.0" or mf.get("episodeSlug") != slug:
        report.asset_errors.append("asset-manifest.json schemaVersion or episodeSlug mismatch.")
    manifest_by_id: dict[str, dict[str, object]] = {}
    raw_assets = mf.get("assets")
    if not isinstance(raw_assets, list) or not raw_assets:
        report.asset_errors.append("asset-manifest.json assets must be a non-empty list.")
    else:
        report.asset_count = len(raw_assets)
        for asset in raw_assets:
            if not isinstance(asset, dict) or not isinstance(asset.get("id"), str):
                report.asset_errors.append("Invalid asset entry in asset-manifest.json.")
                continue
            aid = str(asset["id"])
            if aid in manifest_by_id:
                report.asset_errors.append(f"Duplicate asset id: {aid}.")
                continue
            manifest_by_id[aid] = {str(k): v for k, v in asset.items()}
            if asset.get("category") != "code_graphic":
                report.asset_errors.append(f"Asset {aid} category must be 'code_graphic'.")
            if asset.get("relativePath") is not None or asset.get("availability") != "available":
                report.asset_errors.append(f"Asset {aid} must have relativePath=null and availability='available'.")
            if asset.get("catalogId") not in anims:
                report.asset_errors.append(f"Asset {aid} invalid catalogId {asset.get('catalogId')!r}.")

    # 5. Storyboard scenes
    raw_scenes = sb.get("scenes")
    scene_order: list[str] = []
    scene_durations: dict[str, float] = {}
    scene_trigger_rel: dict[str, float] = {}
    all_visible_chars: set[str] = set()
    scene_to_assets: dict[str, set[str]] = {}
    if not isinstance(raw_scenes, list) or not raw_scenes:
        report.mapper_errors.append("storyboard.json scenes must be a non-empty list.")
        return report

    report.scene_count = len(raw_scenes)
    prev_end = 0.0
    for idx, sc in enumerate(raw_scenes, start=1):
        if not isinstance(sc, dict):
            report.mapper_errors.append(f"Scene #{idx} is not an object.")
            continue
        sc_id = f"scene-{idx:02d}"
        if sc.get("id") != sc_id:
            report.mapper_errors.append(f"Scene #{idx} id must be {sc_id!r}, got {sc.get('id')!r}.")
        scene_order.append(sc_id)
        st, en = sc.get("start"), sc.get("end")
        if not _is_num(st) or not _is_num(en):
            report.mapper_errors.append(f"{sc_id}: start/end must be numeric.")
            continue
        st_f, en_f = float(st), float(en)
        if abs(st_f - prev_end) > 0.001:
            report.mapper_errors.append(f"{sc_id}: gap/overlap (expected {prev_end}, got {st_f}).")
        if en_f - st_f < MIN_SCENE_DURATION_SEC - 1e-6:
            report.mapper_errors.append(f"{sc_id}: duration < 1.5s.")
        prev_end = en_f
        scene_durations[sc_id] = en_f - st_f

        expected_cues = [c.cue_id for c in cues if c.end_sec > st_f + 1e-6 and c.start_sec < en_f - 1e-6]
        if sc.get("cueIds") != expected_cues:
            report.mapper_errors.append(f"{sc_id}: cueIds {sc.get('cueIds')!r} != {expected_cues!r}.")

        setting = sc.get("setting")
        if not isinstance(setting, dict) or setting.get("environmentId") not in envs:
            report.mapper_errors.append(f"{sc_id}: invalid setting.environmentId.")
        cam = sc.get("camera")
        if not isinstance(cam, dict) or cam.get("movement") not in cams:
            report.mapper_errors.append(f"{sc_id}: invalid camera.movement.")

        overlay = sc.get("overlay")
        if not isinstance(overlay, dict):
            report.mapper_errors.append(f"{sc_id}: missing overlay.")
        else:
            for k, lim in (("tag", 18), ("title", 22), ("subtitle", 22), ("onScreenText", 100)):
                v = overlay.get(k)
                if not isinstance(v, str) or not v.strip():
                    report.mapper_errors.append(f"{sc_id}: overlay.{k} missing.")
                else:
                    report.mapper_errors.extend(_check_single_line_no_pipe(v, f"{sc_id}.overlay.{k}", lim))

        actions = sc.get("actions")
        if not isinstance(actions, list) or len(actions) != 1 or not isinstance(actions[0], dict):
            report.mapper_errors.append(f"{sc_id}: must contain exactly 1 action.")
            continue
        act = actions[0]
        comp_id = act.get("componentId")
        if not isinstance(comp_id, str) or comp_id not in anims:
            report.mapper_errors.append(f"{sc_id}: invalid componentId {comp_id!r}.")
            continue
        anim = anims[comp_id]
        req_actors = int(anim["actors"]) if isinstance(anim.get("actors"), int) else 1
        vis = sc.get("visibleCharacters")
        if (
            not isinstance(vis, list)
            or len(vis) != req_actors
            or len(set(vis)) != len(vis)
            or any(not isinstance(c, str) or c not in cast_aliases for c in vis)
        ):
            report.mapper_errors.append(f"{sc_id}: invalid visibleCharacters {vis!r} for {comp_id}.")
        else:
            all_visible_chars.update(vis)
            if act.get("character") != vis[0]:
                report.mapper_errors.append(f"{sc_id}: actions[0].character != visibleCharacters[0].")

        fin_comp = sc.get("financialComponent")
        exp_fin_id = str(anim.get("financialId", ""))
        exp_fin = fins.get(exp_fin_id)
        if (
            not isinstance(fin_comp, dict)
            or exp_fin is None
            or exp_fin.get("status") != "mapped"
            or fin_comp.get("id") != exp_fin_id
            or fin_comp.get("name") != exp_fin.get("name")
            or fin_comp.get("format") != exp_fin.get("format")
        ):
            report.mapper_errors.append(f"{sc_id} ({comp_id}): financialComponent mismatch.")

        # Labels & values
        labels = act.get("labels")
        req_labels = int(anim["labels"]) if isinstance(anim.get("labels"), int) else 0
        raw_limits = anim.get("labelLimits")
        limits = [int(x) for x in raw_limits if isinstance(x, int)] if isinstance(raw_limits, list) else []
        if not isinstance(labels, list) or len(labels) != req_labels:
            report.mapper_errors.append(f"{sc_id} ({comp_id}): expected {req_labels} labels.")
        else:
            for i, lbl in enumerate(labels):
                if not isinstance(lbl, str) or not lbl.strip():
                    report.mapper_errors.append(f"{sc_id}: label[{i}] empty.")
                elif i < len(limits):
                    report.mapper_errors.extend(_check_single_line_no_pipe(lbl, f"{sc_id}.labels[{i}]", limits[i]))

        values = act.get("values")
        req_values = int(anim["values"]) if isinstance(anim.get("values"), int) else 0
        if not isinstance(values, list) or len(values) != req_values:
            report.mapper_errors.append(f"{sc_id} ({comp_id}): expected {req_values} values.")

        # Trigger & cue check
        act_cid = act.get("cueId")
        trig = act.get("triggerWord")
        toff = act.get("timeOffsetSec")
        if not isinstance(act_cid, int) or act_cid not in expected_cues or act_cid not in cue_map:
            report.mapper_errors.append(f"{sc_id}: actions[0].cueId {act_cid!r} not in scene.cueIds.")
        else:
            c_obj = cue_map[act_cid]
            c_text = str(c_obj.get("text", ""))
            c_start = float(c_obj["start"]) if _is_num(c_obj.get("start")) else 0.0
            c_end = float(c_obj["end"]) if _is_num(c_obj.get("end")) else 0.0
            if not isinstance(trig, str) or not trig.strip():
                report.mapper_errors.append(f"{sc_id}: triggerWord empty.")
            else:
                occ = len(re.findall(re.escape(trig), c_text, flags=re.IGNORECASE))
                if occ != 1:
                    report.mapper_errors.append(
                        f"{sc_id}: triggerWord {trig!r} must appear exactly once in cue {act_cid} (found {occ})."
                    )
            if not _is_num(toff):
                report.mapper_errors.append(f"{sc_id}: timeOffsetSec must be numeric.")
            else:
                tf = float(toff)
                if not (c_start - 1e-6 <= tf <= c_end + 1e-6) or not (st_f - 1e-6 <= tf <= en_f + 1e-6):
                    report.mapper_errors.append(
                        f"{sc_id}: timeOffsetSec {tf} outside cue [{c_start},{c_end}] or scene [{st_f},{en_f}]."
                    )
                scene_trigger_rel[sc_id] = tf - st_f

        refs = sc.get("assetRefs")
        if not isinstance(refs, list) or not refs:
            report.asset_errors.append(f"{sc_id}: assetRefs empty.")
        else:
            scene_to_assets[sc_id] = set()
            for ref in refs:
                if not isinstance(ref, str) or ref not in manifest_by_id:
                    report.asset_errors.append(f"{sc_id}: missing assetRef {ref!r}.")
                else:
                    scene_to_assets[sc_id].add(ref)
                    if manifest_by_id[ref].get("catalogId") != comp_id:
                        report.asset_errors.append(f"{sc_id}: asset {ref} catalogId != {comp_id}.")

    if abs(prev_end - duration) > 0.001:
        report.mapper_errors.append(f"Scenes end at {prev_end}s != duration {duration}s.")

    for aid, asset in manifest_by_id.items():
        reused = set(asset["reusedInScenes"]) if isinstance(asset.get("reusedInScenes"), list) else set()
        expected_sc = {sc for sc, refs in scene_to_assets.items() if aid in refs}
        if reused != expected_sc:
            report.asset_errors.append(f"Asset {aid} reusedInScenes {sorted(reused)} != {sorted(expected_sc)}.")

    unresolved = sb.get("unresolved")
    if isinstance(unresolved, list):
        report.unresolved_count = len(unresolved)

    # Optional visualDirection validation for Stickman Mapper 1.1.0 (ST01-ST26)
    if "visualDirection" in sb:
        vd = sb.get("visualDirection")
        if not isinstance(vd, dict):
            report.mapper_errors.append("storyboard.json visualDirection must be an object.")
        else:
            if vd.get("version") != 1:
                report.mapper_errors.append(
                    f"visualDirection.version must be 1, got {vd.get('version')!r}."
                )
            if vd.get("style") != "Stickman Mapper 1.1.0":
                report.mapper_errors.append(
                    f"visualDirection.style must be 'Stickman Mapper 1.1.0', got {vd.get('style')!r}."
                )
            vd_audio = vd.get("audio")
            if not isinstance(vd_audio, str) or not vd_audio.strip():
                report.mapper_errors.append("visualDirection.audio must be a non-empty string ('none' or local asset name).")
            vd_scenes = vd.get("scenes")
            if not isinstance(vd_scenes, list) or not isinstance(raw_scenes, list) or len(vd_scenes) != len(raw_scenes):
                report.mapper_errors.append(
                    "visualDirection.scenes must have 1 entry per storyboard scene in exact order."
                )
            else:
                for sc_obj, vds in zip(raw_scenes, vd_scenes, strict=True):
                    if not isinstance(sc_obj, dict) or not isinstance(vds, dict):
                        report.mapper_errors.append("visualDirection.scenes contains invalid non-object entry.")
                        continue
                    exp_sid = sc_obj.get("id")
                    exp_comp = scene_to_st.get(str(exp_sid))
                    if vds.get("scene") != exp_sid:
                        report.mapper_errors.append(
                            f"visualDirection scene {vds.get('scene')!r} != {exp_sid!r}."
                        )
                    if vds.get("component") != exp_comp:
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}.component {vds.get('component')!r} != {exp_comp!r}."
                        )
                    if vds.get("environment") not in VD_ENVS:
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}.environment must be home|office|city, got {vds.get('environment')!r}."
                        )
                    v_zoom = vds.get("zoom")
                    if not _is_num(v_zoom) or not (1.0 - 1e-6 <= float(v_zoom) <= 1.11 + 1e-6):
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}.zoom must be in [1.00, 1.11], got {v_zoom!r}."
                        )
                    if vds.get("beat") not in VD_BEATS:
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}.beat invalid: {vds.get('beat')!r}."
                        )
                    if vds.get("transition") not in VD_TRANSITIONS:
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}.transition invalid: {vds.get('transition')!r}."
                        )
                    sc_cue_ids = sc_obj.get("cueIds")
                    if not isinstance(sc_cue_ids, list) or len(sc_cue_ids) != 1:
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}: expected exactly 1 cue per scene for fx sync, got {sc_cue_ids!r}."
                        )
                        cue_words: list[str] = []
                    else:
                        c_txt = str(cue_map.get(int(sc_cue_ids[0]), {}).get("text", ""))
                        cue_words = [w.lower() for w in re.findall(r"[0-9A-Za-zÀ-ÿ-]+", c_txt)]
                    fx_list = vds.get("fx")
                    if not isinstance(fx_list, list) or len(fx_list) > 4:
                        report.mapper_errors.append(
                            f"visualDirection.{exp_sid}.fx must be a list of 0..4 items."
                        )
                    else:
                        for fxi, fx_item in enumerate(fx_list):
                            if not isinstance(fx_item, dict):
                                report.mapper_errors.append(f"visualDirection.{exp_sid}.fx[{fxi}] non-object.")
                                continue
                            fw = fx_item.get("word")
                            fs = fx_item.get("sound")
                            if fs not in VD_SOUNDS:
                                report.mapper_errors.append(
                                    f"visualDirection.{exp_sid}.fx[{fxi}].sound invalid: {fs!r}."
                                )
                            if not isinstance(fw, str) or not fw.strip() or any(ch.isspace() for ch in fw):
                                report.mapper_errors.append(
                                    f"visualDirection.{exp_sid}.fx[{fxi}].word must be a single word without spaces: {fw!r}."
                                )
                            elif cue_words:
                                norm_fw = re.sub(r"[^0-9A-Za-zÀ-ÿ-]", "", fw).lower()
                                matches = sum(1 for cw in cue_words if cw == norm_fw)
                                if matches != 1:
                                    report.mapper_errors.append(
                                        f"visualDirection.{exp_sid}.fx[{fxi}].word {fw!r} must appear exactly once in cue "
                                        f"(found {matches})."
                                    )
    if report.unresolved_count != 0:
        report.mapper_errors.append("v2 requires unresolved to be empty [].")

    # 6. characters.json
    char_profile_aliases: set[str] = set()
    if not isinstance(characters_raw, list) or not (1 <= len(characters_raw) <= 12):
        report.mapper_errors.append("characters.json must be a list of 1..12 unique character profiles.")
    else:
        for prof in characters_raw:
            if not isinstance(prof, dict):
                report.mapper_errors.append("characters.json contains non-object entry.")
                continue
            al = prof.get("alias")
            sh = prof.get("shirt")
            hr = prof.get("hair")
            if not isinstance(al, str) or al not in cast_aliases:
                report.mapper_errors.append(f"characters.json alias {al!r} not in storyboard cast.")
            elif al in char_profile_aliases:
                report.mapper_errors.append(f"characters.json duplicate alias: {al}.")
            else:
                char_profile_aliases.add(al)
            if not isinstance(sh, str) or not HEX6_RE.match(sh):
                report.mapper_errors.append(f"characters.json {al}: shirt must be 6-digit hex without '#'.")
            if hr not in {"bun", "crop", "wave"}:
                report.mapper_errors.append(f"characters.json {al}: hair must be bun|crop|wave, got {hr!r}.")
        missing_vis = all_visible_chars - char_profile_aliases
        if missing_vis:
            report.mapper_errors.append(f"characters.json missing visibleCharacters: {sorted(missing_vis)}.")

    # 7. scene-layout.json
    valid_kinds = {"actor", "coin", "jar", "bag", "box", "bar", "label", "price", "path"}
    scene_objects: dict[str, dict[str, dict[str, object]]] = {}
    if not isinstance(layout_raw, list) or len(layout_raw) != len(scene_order):
        report.mapper_errors.append("scene-layout.json must have 1 row per scene in order.")
    else:
        for exp_sc, row in zip(scene_order, layout_raw, strict=True):
            if not isinstance(row, dict) or row.get("scene") != exp_sc:
                report.mapper_errors.append(f"scene-layout.json row mismatch for {exp_sc}.")
                continue
            objs = row.get("objects")
            if not isinstance(objs, list) or not (1 <= len(objs) <= 32):
                report.mapper_errors.append(f"scene-layout.json {exp_sc}: objects must have 1..32 items.")
                continue
            obj_map: dict[str, dict[str, object]] = {}
            for o in objs:
                if not isinstance(o, dict):
                    report.mapper_errors.append(f"scene-layout.json {exp_sc}: non-object item.")
                    continue
                oid = o.get("id")
                kind = o.get("kind")
                size = o.get("size")
                if not isinstance(oid, str) or not V2_OBJ_ID_RE.match(oid):
                    report.mapper_errors.append(f"scene-layout.json {exp_sc}: invalid object id {oid!r}.")
                    continue
                if oid in obj_map:
                    report.mapper_errors.append(f"scene-layout.json {exp_sc}: duplicate object id {oid!r}.")
                    continue
                if not isinstance(kind, str) or kind not in valid_kinds:
                    report.mapper_errors.append(f"scene-layout.json {exp_sc}.{oid}: invalid kind {kind!r}.")
                    continue
                _check_v2_point(o.get("at"), f"scene-layout.{exp_sc}.{oid}.at", report.mapper_errors)
                if "color" in o and (not isinstance(o["color"], str) or not HEX6_RE.match(o["color"])):
                    report.mapper_errors.append(f"scene-layout.{exp_sc}.{oid}.color must be 6-digit hex.")
                if not _is_num(size):
                    report.mapper_errors.append(f"scene-layout.{exp_sc}.{oid}.size must be numeric.")
                else:
                    sz = float(size)
                    if kind == "path":
                        if not (1 <= sz <= 8):
                            report.mapper_errors.append(f"{exp_sc}.{oid}: path size must be 1..8.")
                    elif kind == "actor":
                        if not (8 <= sz <= 150):
                            report.mapper_errors.append(f"{exp_sc}.{oid}: actor size must be 8..150.")
                    elif kind == "label":
                        if not (8 <= sz <= 55):
                            report.mapper_errors.append(f"{exp_sc}.{oid}: label size must be 8..55.")
                    elif kind == "price":
                        if not (8 <= sz <= 48):
                            report.mapper_errors.append(f"{exp_sc}.{oid}: price size must be 8..48.")
                    elif not (8 <= sz <= 220):
                        report.mapper_errors.append(f"{exp_sc}.{oid}: size must be 8..220.")
                if kind == "actor":
                    if o.get("actor") not in char_profile_aliases:
                        report.mapper_errors.append(f"{exp_sc}.{oid}: actor {o.get('actor')!r} not in characters.json.")
                    if o.get("mood") not in {"happy", "sad", "wow"}:
                        report.mapper_errors.append(f"{exp_sc}.{oid}: invalid actor mood {o.get('mood')!r}.")
                elif kind == "label":
                    txt = o.get("text")
                    if not isinstance(txt, str) or not txt.strip() or "\n" in txt or len(txt) > 32:
                        report.mapper_errors.append(f"{exp_sc}.{oid}: label text must be single-line 1..32 chars.")
                elif kind == "price":
                    if style != "B15":
                        report.mapper_errors.append(f"{exp_sc}.{oid}: kind 'price' is only allowed in B15.")
                    amt = o.get("amount")
                    if isinstance(amt, bool) or not isinstance(amt, int) or not (0 <= amt <= 10**12):
                        report.mapper_errors.append(f"{exp_sc}.{oid}: price amount must be int 0..10^12.")
                elif kind == "path":
                    pts = o.get("points")
                    if not isinstance(pts, list) or not (2 <= len(pts) <= 128):
                        report.mapper_errors.append(f"{exp_sc}.{oid}: path points must have 2..128 pairs.")
                    else:
                        for p in pts:
                            if not isinstance(p, list) or len(p) != 2 or not _is_num(p[0]) or not _is_num(p[1]):
                                report.mapper_errors.append(f"{exp_sc}.{oid}: invalid path point {p!r}.")
                                break
                obj_map[oid] = {str(k): v for k, v in o.items()}
            scene_objects[exp_sc] = obj_map

    # 8. stroke-plan.json
    scene_strokes: dict[str, dict[str, tuple[float, float]]] = {}
    scene_stroke_intervals: dict[str, list[tuple[float, float, str]]] = {}
    if not isinstance(stroke_raw, list) or len(stroke_raw) != len(scene_order):
        report.mapper_errors.append("stroke-plan.json must have 1 row per scene in order.")
    else:
        for exp_sc, row in zip(scene_order, stroke_raw, strict=True):
            if not isinstance(row, dict) or row.get("scene") != exp_sc or not isinstance(row.get("strokes"), list):
                report.mapper_errors.append(f"stroke-plan.json invalid row for {exp_sc}.")
                continue
            strokes = row["strokes"]
            sc_dur = scene_durations.get(exp_sc, 0.0)
            if style == "B15":
                if len(strokes) != 0:
                    report.mapper_errors.append(f"stroke-plan.json {exp_sc}: B15 must have empty strokes [].")
                scene_strokes[exp_sc] = {}
                scene_stroke_intervals[exp_sc] = []
            elif style == "B9":
                obj_ids = set(scene_objects.get(exp_sc, {}).keys())
                seen_targets: set[str] = set()
                prev_stroke_end = -1e-9
                st_map: dict[str, tuple[float, float]] = {}
                intervals: list[tuple[float, float, str]] = []
                for s_item in strokes:
                    if not isinstance(s_item, dict):
                        report.mapper_errors.append(f"stroke-plan.json {exp_sc}: non-object stroke.")
                        continue
                    tgt = s_item.get("target")
                    s_at = s_item.get("at")
                    s_dur = s_item.get("duration")
                    if not isinstance(tgt, str) or tgt not in obj_ids:
                        report.mapper_errors.append(f"stroke-plan.json {exp_sc}: unknown target {tgt!r}.")
                        continue
                    if tgt in seen_targets:
                        report.mapper_errors.append(f"stroke-plan.json {exp_sc}: duplicate stroke target {tgt!r}.")
                        continue
                    seen_targets.add(tgt)
                    if not _is_num(s_at) or not _is_num(s_dur) or float(s_at) < 0 or float(s_dur) <= 0:
                        report.mapper_errors.append(f"stroke-plan.json {exp_sc}.{tgt}: invalid at/duration.")
                        continue
                    s_start = float(s_at)
                    s_end = s_start + float(s_dur)
                    if s_start < prev_stroke_end - 1e-6:
                        report.mapper_errors.append(
                            f"stroke-plan.json {exp_sc}.{tgt}: overlapping/parallel stroke "
                            f"({s_start:.3f} < prev end {prev_stroke_end:.3f})."
                        )
                    if s_end > sc_dur + 1e-6:
                        report.mapper_errors.append(
                            f"stroke-plan.json {exp_sc}.{tgt}: stroke ends at {s_end:.3f}s > scene {sc_dur:.3f}s."
                        )
                    prev_stroke_end = s_end
                    st_map[tgt] = (s_start, s_end)
                    intervals.append((s_start, s_end, tgt))
                if seen_targets != obj_ids:
                    missing_st = sorted(obj_ids - seen_targets)
                    report.mapper_errors.append(
                        f"stroke-plan.json {exp_sc}: B9 must have 1 stroke per object; missing {missing_st}."
                    )
                scene_strokes[exp_sc] = st_map
                scene_stroke_intervals[exp_sc] = intervals

    # 9. animation-timeline.json
    b9_meaningful_coin_drag = False
    if not isinstance(timeline_raw, list) or len(timeline_raw) != len(scene_order):
        report.mapper_errors.append("animation-timeline.json must have 1 row per scene in order.")
    else:
        for exp_sc, row in zip(scene_order, timeline_raw, strict=True):
            if not isinstance(row, dict) or row.get("scene") != exp_sc or not isinstance(row.get("events"), list):
                report.mapper_errors.append(f"animation-timeline.json invalid row for {exp_sc}.")
                continue
            events = row["events"]
            if len(events) > 64:
                report.mapper_errors.append(f"animation-timeline.json {exp_sc}: > 64 events.")
            sc_dur = scene_durations.get(exp_sc, 0.0)
            trig_rel = scene_trigger_rel.get(exp_sc, 0.0)
            obj_map = scene_objects.get(exp_sc, {})
            per_target_intervals: dict[str, list[tuple[float, float]]] = {}
            all_b9_intervals: list[tuple[float, float, str]] = []
            obj_positions: dict[str, tuple[float, float]] = {}
            for oid, odata in obj_map.items():
                pt = odata.get("at")
                if isinstance(pt, list) and len(pt) == 2 and _is_num(pt[0]) and _is_num(pt[1]):
                    obj_positions[oid] = (float(pt[0]), float(pt[1]))

            for ev_idx, ev in enumerate(events):
                if not isinstance(ev, dict):
                    report.mapper_errors.append(f"animation-timeline.{exp_sc}[{ev_idx}]: non-object.")
                    continue
                tgt = ev.get("target")
                etype = ev.get("type")
                edur = ev.get("duration")
                if not isinstance(tgt, str) or tgt not in obj_map:
                    report.mapper_errors.append(f"animation-timeline.{exp_sc}[{ev_idx}]: unknown target {tgt!r}.")
                    continue
                t_start = _resolve_v2_time(
                    ev.get("at"), ev.get("offset"), trig_rel, f"animation-timeline.{exp_sc}[{ev_idx}]", report.mapper_errors
                )
                if t_start is None:
                    continue
                if not _is_num(edur) or float(edur) < 0.1 - 1e-9:
                    report.mapper_errors.append(f"animation-timeline.{exp_sc}[{ev_idx}]: duration must be >= 0.1.")
                    continue
                dur_f = float(edur)
                t_end = t_start + dur_f
                if t_start < -1e-6 or t_end > sc_dur + 1e-6:
                    report.mapper_errors.append(
                        f"animation-timeline.{exp_sc}.{tgt}: [{t_start:.3f}, {t_end:.3f}] outside scene [0, {sc_dur:.3f}]."
                    )
                for p_st, p_en in per_target_intervals.get(tgt, []):
                    if t_start < p_en - 1e-6 and t_end > p_st + 1e-6:
                        report.mapper_errors.append(
                            f"animation-timeline.{exp_sc}.{tgt}: overlapping events on same object."
                        )
                per_target_intervals.setdefault(tgt, []).append((t_start, t_end))

                okind = str(obj_map[tgt].get("kind", ""))
                if style == "B9":
                    if etype not in {"move", "drag"}:
                        report.mapper_errors.append(f"animation-timeline.{exp_sc}.{tgt}: B9 type must be move|drag.")
                    if okind == "path":
                        report.mapper_errors.append(f"animation-timeline.{exp_sc}.{tgt}: cannot move/drag path.")
                    to_pt = _check_v2_point(ev.get("to"), f"animation-timeline.{exp_sc}.{tgt}.to", report.mapper_errors)
                    for b_st, b_en, b_tgt in all_b9_intervals:
                        if t_start < b_en - 1e-6 and t_end > b_st + 1e-6:
                            report.mapper_errors.append(
                                f"animation-timeline.{exp_sc}: simultaneous B9 movements ({tgt} & {b_tgt})."
                            )
                    all_b9_intervals.append((t_start, t_end, tgt))
                    st_info = scene_strokes.get(exp_sc, {}).get(tgt)
                    if st_info is not None and t_start < st_info[1] - 1e-6:
                        report.mapper_errors.append(
                            f"animation-timeline.{exp_sc}.{tgt}: starts at {t_start:.3f}s before stroke finishes ({st_info[1]:.3f}s)."
                        )
                    if etype == "drag":
                        for s_st, s_en, s_tgt in scene_stroke_intervals.get(exp_sc, []):
                            if s_st < t_end - 1e-6 and s_en > t_start + 1e-6:
                                report.mapper_errors.append(
                                    f"animation-timeline.{exp_sc}.{tgt}: drag [{t_start:.3f},{t_end:.3f}] overlaps stroke {s_tgt} [{s_st:.3f},{s_en:.3f}]."
                                )
                        if okind == "coin" and to_pt is not None and tgt in obj_positions:
                            dist = math.hypot(to_pt[0] - obj_positions[tgt][0], to_pt[1] - obj_positions[tgt][1])
                            if dur_f >= 0.5 - 1e-6 and dist >= 40.0 - 1e-6:
                                b9_meaningful_coin_drag = True
                    if to_pt is not None:
                        obj_positions[tgt] = to_pt
                elif style == "B15":
                    if etype not in {"move", "point", "bounce", "pop"}:
                        report.mapper_errors.append(
                            f"animation-timeline.{exp_sc}.{tgt}: B15 type must be move|point|bounce|pop."
                        )
                    if etype == "move":
                        if okind == "path":
                            report.mapper_errors.append(f"animation-timeline.{exp_sc}.{tgt}: cannot move path.")
                        _check_v2_point(ev.get("to"), f"animation-timeline.{exp_sc}.{tgt}.to", report.mapper_errors)
                    if etype == "point" and okind != "actor":
                        report.mapper_errors.append(f"animation-timeline.{exp_sc}.{tgt}: point only valid for actor.")

    if style == "B9" and not b9_meaningful_coin_drag:
        report.mapper_errors.append(
            "B9 requires at least one meaningful coin drag (duration >= 0.5s and distance >= 40 units)."
        )

    # 10. camera-plan.json
    if not isinstance(camera_raw, list) or len(camera_raw) != len(scene_order):
        report.mapper_errors.append("camera-plan.json must have 1 row per scene in order.")
    else:
        for exp_sc, row in zip(scene_order, camera_raw, strict=True):
            if not isinstance(row, dict) or row.get("scene") != exp_sc or not _is_num(row.get("zoom")):
                report.mapper_errors.append(f"camera-plan.json invalid row for {exp_sc}.")
                continue
            zm = float(row["zoom"])
            if style == "B9" and abs(zm - 1.0) > 1e-6:
                report.mapper_errors.append(f"camera-plan.json {exp_sc}: B9 zoom must be 1, got {zm}.")
            elif style == "B15" and not (1.0 - 1e-6 <= zm <= 1.08 + 1e-6):
                report.mapper_errors.append(f"camera-plan.json {exp_sc}: B15 zoom must be 1..1.08, got {zm}.")

    # 11. audio-plan.json
    if audio_plan.get("bgm") not in {"none", "local"}:
        report.mapper_errors.append(f"audio-plan.json bgm must be 'none' or 'local', got {audio_plan.get('bgm')!r}.")
    effects = audio_plan.get("effects")
    if not isinstance(effects, list) or len(effects) > 80:
        report.mapper_errors.append("audio-plan.json effects must be a list of <= 80 items.")
    else:
        for eidx, eff in enumerate(effects):
            if not isinstance(eff, dict):
                report.mapper_errors.append(f"audio-plan.effects[{eidx}] non-object.")
                continue
            esc = eff.get("scene")
            if not isinstance(esc, str) or esc not in scene_durations:
                report.mapper_errors.append(f"audio-plan.effects[{eidx}] invalid scene {esc!r}.")
                continue
            et = _resolve_v2_time(
                eff.get("at"), eff.get("offset"), scene_trigger_rel.get(esc, 0.0), f"audio-plan.effects[{eidx}]", report.mapper_errors
            )
            if et is not None and not (-1e-6 <= et <= scene_durations[esc] + 1e-6):
                report.mapper_errors.append(f"audio-plan.effects[{eidx}] time {et:.3f}s outside {esc}.")
            if eff.get("sound") not in {"coin", "tap", "tick", "lock"}:
                report.mapper_errors.append(f"audio-plan.effects[{eidx}] invalid sound {eff.get('sound')!r}.")
            db = eff.get("db")
            if not _is_num(db) or not (-42.0 <= float(db) <= -10.0):
                report.mapper_errors.append(f"audio-plan.effects[{eidx}] db must be in [-42, -10].")

    # 12. render-config.json (+ optional vignetteOverlay)
    cw = render_cfg.get("captionWords")
    if (
        render_cfg.get("width") != 1080
        or render_cfg.get("height") != 1920
        or render_cfg.get("fps") != 30
        or isinstance(cw, bool)
        or not isinstance(cw, int)
        or not (1 <= cw <= 5)
    ):
        report.mapper_errors.append(
            "render-config.json must have width=1080, height=1920, fps=30, captionWords in 1..5."
        )

    allowed_extra_files: set[str] = set()
    vig = render_cfg.get("vignetteOverlay")
    if vig is not None:
        if not isinstance(vig, dict):
            report.mapper_errors.append("render-config.json vignetteOverlay must be an object.")
        else:
            vfile = vig.get("file")
            vop = vig.get("opacity")
            vblend = vig.get("blendMode")
            if vfile != "vignette.png":
                report.mapper_errors.append(
                    f"render-config.json vignetteOverlay.file must be 'vignette.png', got {vfile!r}."
                )
            elif not (episode_dir / "vignette.png").exists():
                report.asset_errors.append("render-config.json declares vignetteOverlay but vignette.png is missing.")
            else:
                allowed_extra_files.add("vignette.png")
            if not _is_num(vop) or not (0.0 < float(vop) <= 1.0):
                report.mapper_errors.append("render-config.json vignetteOverlay.opacity must be in (0, 1].")
            if vblend not in {"normal", "multiply", "overlay"}:
                report.mapper_errors.append(
                    f"render-config.json vignetteOverlay.blendMode must be normal|multiply|overlay, got {vblend!r}."
                )

    # 13. ZIP check (exact 12 files at flat root, no extras, <= 4 MiB)
    if zip_path is not None:
        if not zip_path.exists():
            report.zip_errors.append(f"ZIP file not found: {zip_path}")
        else:
            with zipfile.ZipFile(zip_path, "r") as zf:
                infos = zf.infolist()
                names = [i.filename for i in infos]
                for info in infos:
                    if "/" in info.filename or "\\" in info.filename:
                        report.zip_errors.append(f"v2 ZIP must be flat root (no subfolders): {info.filename}")
                    if info.file_size > MAX_FILE_BYTES:
                        report.zip_errors.append(f"v2 ZIP file {info.filename} exceeds 4 MiB.")
                name_set = set(names)
                if len(names) != len(name_set):
                    report.zip_errors.append("v2 ZIP contains duplicate filenames.")
                expected_zip_files = V2_REQUIRED_FILES | allowed_extra_files
                missing_zip = sorted(expected_zip_files - name_set)
                extra_zip = sorted(name_set - expected_zip_files)
                for m in missing_zip:
                    report.zip_errors.append(f"v2 ZIP missing required file: {m}")
                for ex in extra_zip:
                    report.zip_errors.append(f"v2 ZIP contains forbidden extra file: {ex}")

    return report


def main() -> int:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(
        description="Validate konten-ig-stickman packs (v1.1.0 + AGY Preproduction 2.0.0 for B9/B15)."
    )
    parser.add_argument(
        "--catalog-path",
        type=Path,
        default=Path(".agents/skills/konten-ig-stickman/catalogs/catalog.json"),
        help="Path to permanent catalog.json.",
    )
    parser.add_argument(
        "--director-styles-path",
        type=Path,
        default=None,
        help="Optional path to director-styles.json (defaults to sibling of catalog.json).",
    )
    parser.add_argument(
        "--episode-dir",
        type=Path,
        help="Path to episode directory.",
    )
    parser.add_argument(
        "--zip-path",
        type=Path,
        default=None,
        help="Optional path to episode ZIP archive.",
    )
    parser.add_argument(
        "--v2",
        action="store_true",
        help="Force AGY Preproduction 2.0.0 (12-file B9/B15) validation.",
    )
    parser.add_argument(
        "--test-voices",
        action="store_true",
        help="Verify all 3 character voice alias resolutions.",
    )
    parser.add_argument(
        "--test-director-styles",
        action="store_true",
        help="Verify all 25 DoorlessAI director styles (A1-A10, B1-B15).",
    )
    args = parser.parse_args()

    resolved_styles_path = (
        args.director_styles_path
        if args.director_styles_path is not None
        else args.catalog_path.parent / "director-styles.json"
    )

    exit_code = 0
    if args.test_voices:
        v_errs = verify_all_voice_aliases(args.catalog_path)
        if v_errs:
            print("VOICE_ALIAS_TEST: FAIL")
            for err in v_errs:
                print(f"  - {err}")
            exit_code = 1
        else:
            print("VOICE_ALIAS_TEST: PASS (devlin, sari-dewi, anya-geraldine verified)")

    if args.test_director_styles:
        d_errs = verify_director_styles_catalog(resolved_styles_path)
        if d_errs:
            print("DIRECTOR_STYLES_TEST: FAIL")
            for err in d_errs:
                print(f"  - {err}")
            exit_code = 1
        else:
            print("DIRECTOR_STYLES_TEST: PASS (25 styles A1-A10 & B1-B15 verified)")

    if args.episode_dir is not None:
        use_v2 = args.v2 or (args.episode_dir / "director.json").exists()
        if use_v2:
            report = validate_v2_episode(
                args.episode_dir,
                args.catalog_path,
                args.zip_path,
            )
        else:
            report = validate_episode(
                args.episode_dir,
                args.catalog_path,
                args.zip_path,
                resolved_styles_path,
            )
        summary = {
            "contractVersion": "2.0.0" if use_v2 else "1.1.0",
            "directorStyle": report.director_style or "classic",
            "wordCount": report.word_count,
            "cueCount": report.cue_count,
            "sceneCount": report.scene_count,
            "assetCount": report.asset_count,
            "unresolvedCount": report.unresolved_count,
            "status": {
                "lolos_validasi_editorial_dan_mapper": report.lolos_validasi_editorial_dan_mapper,
                "siap_uji_importir_codex": report.siap_uji_importir_codex,
                "mp4_sudah_dibuat": False,
            },
            "warnings": report.warnings,
            "editorialErrors": report.editorial_errors,
            "mapperErrors": report.mapper_errors,
            "assetErrors": report.asset_errors,
            "zipErrors": report.zip_errors,
        }
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        if not report.lolos_validasi_editorial_dan_mapper:
            exit_code = 1

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
