"""Local validator for konten-ig-stickman pre-production packs (Mapper Catalog 1.1.0 + Director Styles)."""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

MAX_FILE_BYTES: int = 4 * 1024 * 1024
MAX_DURATION_SEC: float = 600.0
MAX_B12_DURATION_SEC: float = 120.0
MIN_SCENE_DURATION_SEC: float = 1.5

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


def main() -> int:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(
        description="Validate konten-ig-stickman packs against Mapper Catalog 1.1.0 + Director Styles."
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
        report = validate_episode(
            args.episode_dir,
            args.catalog_path,
            args.zip_path,
            resolved_styles_path,
        )
        summary = {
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
