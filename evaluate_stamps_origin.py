"""Evaluate how many downloaded FITS stamps come from DECaLS, DECaPS, or other programs."""

from __future__ import annotations

from pathlib import Path

import astropy.units as u
import pandas as pd
from astropy.coordinates import SkyCoord
from astropy.io import fits

ROOT_DIR = Path(__file__).resolve().parent
STAMPS_DIR = ROOT_DIR / "stamps_decals"
DEFAULT_GALS_CSV = Path("/home/mardom/Rubin-LSST-Research/VVV-Rubin-GAlaxies/data/nirgc2_gals.csv")


def safe_header_dict(hdr: fits.Header) -> dict[str, object]:
    """Extract header key/value pairs resiliently when archival cards are malformed."""
    out: dict[str, object] = {}
    for card in hdr.cards:
        raw_img = getattr(card, "_image", "") or ""
        try:
            card.verify("silentfix")
            key = card.keyword
            val = card.value
        except Exception:
            raw = raw_img or card.image
            key = raw[:8].strip()
            val = raw[10:].split("/")[0].strip().strip("'")
        if key and key not in ("COMMENT", "HISTORY", "") and key not in out:
            out[key] = val
    return out


def classify_survey(row: pd.Series) -> str:
    """Classify a FITS cutout into DECaLS, DECaPS, DECam PI programs, or archival Mosaic."""
    coll = str(row["coll_slug"]).lower()
    propid = str(row["propid"]).upper()
    survey = str(row["survey"]).lower()
    instr = str(row["instrume"]).lower()

    if any(tok in coll or tok in survey for tok in ("ls_dr", "decals", "legacy")) or propid == "2014B-0404":
        return "DECaLS (Legacy Surveys)"
    if "decaps" in coll or "decaps" in survey or propid in {"2016A-0327", "2016B-0279", "2018A-0251", "2018B-0271"}:
        return "DECaPS"
    if instr == "decam":
        return "Other CTIO 4m / DECam PI programs"
    return f"Archival NOAO ({row['instrume'] or 'other'})"


def main() -> None:
    files = sorted(STAMPS_DIR.glob("*.fits"))
    print(f"Inspecting {len(files)} FITS files in {STAMPS_DIR}...\n")
    if not files:
        return

    records = []
    for fpath in files:
        gid, rest = fpath.stem.split("_", 1)
        coll_slug, band = rest.rsplit("_", 1)
        merged: dict[str, object] = {}
        with fits.open(fpath) as hdul:
            for hdu in hdul:
                for k, v in safe_header_dict(hdu.header).items():
                    if k not in merged or merged[k] in ("", None):
                        merged[k] = v

        records.append(
            {
                "file": fpath.name,
                "gid": gid,
                "coll_slug": coll_slug,
                "band": band,
                "propid": str(merged.get("PROPID") or merged.get("DTPROPID") or ""),
                "pi": str(merged.get("DTPI") or merged.get("PROPOSER") or ""),
                "instrume": str(merged.get("INSTRUME") or ""),
                "proctype": str(merged.get("PROCTYPE") or ""),
                "plqueue": str(merged.get("PLQUEUE") or ""),
                "survey": str(merged.get("SURVEY") or merged.get("SURVEYID") or ""),
                "object": str(merged.get("OBJECT") or ""),
                "date_obs": str(merged.get("DATE-OBS") or "")[:10],
            }
        )

    df = pd.DataFrame(records)
    df["category"] = df.apply(classify_survey, axis=1)

    for cat_name in ("DECaLS (Legacy Surveys)", "DECaPS"):
        sub = df[df["category"] == cat_name]
        print(f"{cat_name:28s}: {len(sub):3d} FITS images across {sub['gid'].nunique():3d} galaxies")
    for cat_name, sub in df[~df["category"].isin(["DECaLS (Legacy Surveys)", "DECaPS"])].groupby("category"):
        print(f"{cat_name:28s}: {len(sub):3d} FITS images across {sub['gid'].nunique():3d} galaxies")
    print(f"{'Total':28s}: {len(df):3d} FITS images across {df['gid'].nunique():3d} unique galaxies\n")

    prog_summary = (
        df.groupby(["propid", "coll_slug", "instrume"])
        .agg(
            fits_files=("file", "count"),
            galaxies=("gid", "nunique"),
            pis=("pi", lambda s: "/".join(sorted({x for x in s if x}))),
            bands=("band", lambda s: ",".join(sorted(set(s)))),
            plqueues=("plqueue", lambda s: ",".join(sorted({x for x in s if x}))),
            sample_object=("object", lambda s: next((x for x in s if x), "")),
        )
        .reset_index()
        .sort_values(["fits_files", "propid"], ascending=[False, True])
    )
    print("Breakdown by NOIRLab Proposal ID:")
    print(prog_summary.to_string(index=False))

    if DEFAULT_GALS_CSV.is_file():
        gals = pd.read_csv(DEFAULT_GALS_CSV)
        sc = SkyCoord(ra=gals["ALPHA"].to_numpy() * u.deg, dec=gals["DELTA"].to_numpy() * u.deg, frame="icrs")
        l_signed = ((sc.galactic.l.deg + 180.0) % 360.0) - 180.0
        b_deg = sc.galactic.b.deg
        print(f"\nTarget catalog sky footprint ({DEFAULT_GALS_CSV.name}, N={len(gals)}):")
        print(f"  Galactic l: [{l_signed.min():.2f}, {l_signed.max():.2f}] deg")
        print(f"  Galactic b: [{b_deg.min():.2f}, {b_deg.max():.2f}] deg (|b| <= {abs(b_deg).max():.2f} deg)")


if __name__ == "__main__":
    main()
