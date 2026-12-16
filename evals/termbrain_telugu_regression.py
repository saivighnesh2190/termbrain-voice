"""Synthetic Telugu–English TermBrain Voice router probes. No dependencies or network."""
import argparse
import sys
from pathlib import Path

CASES = [
    ["C01","వైఫైలో ఏ network కనిపించడం లేదు",["network"]],
    ["C02","మైక్‌లో నా voice రావడం లేదు",["audio"]],
    ["C03","బ్లూటూత్‌లో earbuds pair అవ్వట్లేదు",["bluetooth"]],
    ["C04","గ్రబ్‌ స్క్రీన్ తర్వాత laptop బూట్ అవ్వట్లేదు",["boot"]],
    ["C05","browser తెరిస్తే laptop ఫ్రీజ్ అవుతోంది",["performance"]],
    ["C06","అప్‌డేట్ చేస్తుంటే keyring error వస్తోంది",["packages"]],
    ["C07","డిస్క్‌ నిండిపోయింది, file save అవ్వట్లేదు",["disk"]],
    ["C08","charger పెట్టినా బ్యాటరీ ఛార్జ్ అవ్వట్లేదు",["power"]],
    ["C09","background fan noise ఉందా?",["performance"]],
    ["C10","dynamic wallpaper ఎలా మార్చాలి?",["general"]],
    ["C11","WiFi కూడా పని చేయడం లేదు, mic కూడా పని చేయడం లేదు",["network","audio"],"unordered"],
    ["C12","mic కూడా పని చేయడం లేదు, WiFi కూడా పని చేయడం లేదు",["audio","network"],"unordered"],
    ["G01","WiFi పని చేస్తోంది, కానీ mic పని చేయడం లేదు",["audio"],"gap"],
    ["G02","mic పని చేస్తోంది, కానీ WiFi పని చేయడం లేదు",["network"],"gap"],
    ["G03","Wi‑Fi పని చేయడం లేదు",["network"],"gap"],
    ["G04","Wi‐Fi పని చేయడం లేదు",["network"],"gap"],
    ["C13","Wi-Fi పని చేయడం లేదు",["network"]],
    ["G05","mic పని చేయడం లేదు, WiFi బాగుంది",["audio"],"gap"],
    ["G06","WiFi పని చేయడం లేదు, mic బాగుంది",["network"],"gap"],
    ["G07","వైఫైలో సమస్య లేదు, మైక్‌లో సమస్య ఉంది",["audio"],"gap"],
    ["G08","వైఫైలో సమస్య ఉంది, మైక్‌లో సమస్య లేదు",["network"],"gap"],
    ["G09","WiFi kaadu, mic pani cheyatledu",["audio"],"gap"],
    ["G10","mic kaadu, WiFi pani cheyatledu",["network"],"gap"],
    ["C14","update తర్వాత మైక్ పనిచేయట్లేదు",["audio","packages"]],
    ["G11","అప్‌డేట్ తర్వాత మైక్ పనిచేయట్లేదు",["audio"],"gap"],
    ["G12","WiFi బాగుంది, mic కూడా బాగుంది, కానీ battery త్వరగా అయిపోతోంది",["power"],"gap"],
    ["G13","battery త్వరగా అయిపోతోంది, కానీ WiFi, mic రెండూ బాగున్నాయి",["power"],"gap"],
]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="Path to the TermBrain Voice checkout")
    parser.add_argument("--strict-gaps", action="store_true", help="Fail if proposed behavior is not met")
    args = parser.parse_args()
    root = args.repo.resolve()
    if not (root / "termbrain_voice" / "router.py").is_file():
        parser.error("--repo must point to a TermBrain Voice checkout")
    sys.path.insert(0, str(root))
    from termbrain_voice.router import route

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    pass_count = fail_count = gap_count = gap_met = 0
    for case_id, transcript, expected, *mode in CASES:
        got = route(transcript)
        kind = mode[0] if mode else "exact"
        if kind == "gap":
            ok = got[:1] == expected
            gap_count += 1
            gap_met += int(ok)
            status = "GAP MET" if ok else ("RANKING GAP" if expected[0] in got else "MISSING TOPIC")
        else:
            ok = sorted(got) == sorted(expected) if kind == "unordered" else got == expected
            pass_count += int(ok)
            fail_count += int(not ok)
            status = "PASS" if ok else "FAIL"
        scope = "top 1" if kind == "gap" else ("unordered topics" if kind == "unordered" else "all topics")
        print(f"{case_id} {status} ({scope}): {transcript}\n    expected={expected} actual={got}")
    print(f"\nRegression checks: {pass_count}/{pass_count+fail_count} passed")
    print(f"Proposed behavior: {gap_met}/{gap_count} met, {gap_count-gap_met} open")
    return int(bool(fail_count or (args.strict_gaps and gap_met != gap_count)))

if __name__ == "__main__":
    sys.exit(main())
