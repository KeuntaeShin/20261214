"""기능 · 테스트 ID 검사의 공통 로직.

`notes/FEATURE_MAP.md`(매핑)와 테스트 파일의 ID 주석이 맞는지 본다.
- ID 형식: F-{DOMAIN}-{NNN} · T-{DOMAIN}-{NNN}-{TYPE}-{NNN}
- 중복: 기능 ID 중복 · 테스트 ID 중복
- 어긋남: 매핑의 테스트 ID ↔ 테스트 주석(`# 기능: … · F-… · T-…`) · 함수 이름
- 테스트 칸이 빈 행(테스트 전 기능)은 건너뛴다.
- 문제 1 테스트(`test_1_*.py`)는 베이스라인 뒤라 ID 주석이 없다. 매핑의 이름이 그 파일에 있으면 통과시킨다.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAP_PATH = ROOT / "notes" / "FEATURE_MAP.md"
TEST_DIRS = [ROOT / "catalog" / "tests", ROOT / "reservations" / "tests"]

DOMAINS = ("CATALOG", "PRICING", "PICKUP", "COMMON")
TYPES = ("FUNC", "REG", "INT", "PERF")
FEATURE_ID = re.compile(rf"^F-({'|'.join(DOMAINS)})-(\d{{3}})$")
TEST_ID = re.compile(rf"^T-({'|'.join(DOMAINS)})-(\d{{3}})-({'|'.join(TYPES)})-(\d{{3}})$")
COMMENT = re.compile(r"^\s*#\s*기능:.*·\s*(F-\S+)\s*·\s*(T-\S+)\s*$")
DEF = re.compile(r"^\s*def\s+(test_\w+)\s*\(")


def read_map():
    """매핑 표의 행을 읽는다. [(기능 ID, 기능, 코드, [(테스트 ID, 이름)], 검증 기준 번호)]"""
    rows = []
    for line in MAP_PATH.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| F-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        cells += [""] * (5 - len(cells))
        tests = []
        for part in filter(None, (p.strip() for p in cells[3].split(" · "))):
            tid, _, name = part.partition("→")
            tests.append((tid.strip(), name.strip()))
        rows.append((cells[0], cells[1], cells[2], tests, cells[4]))
    return rows


def read_test_files():
    """테스트 파일에서 함수 이름과 ID 주석을 읽는다.

    반환: (함수 이름 → 파일 이름, 테스트 ID → (기능 ID, 함수 이름, 파일 이름), 주석 안의 중복 테스트 ID 목록)
    """
    defs, commented, dup = {}, {}, []
    for folder in TEST_DIRS:
        for path in sorted(folder.glob("test_*.py")):
            lines = path.read_text(encoding="utf-8").splitlines()
            for i, line in enumerate(lines):
                m = DEF.match(line)
                if m:
                    defs[m.group(1)] = path.name
                c = COMMENT.match(line)
                if not c:
                    continue
                nxt = next((DEF.match(x) for x in lines[i + 1:] if x.strip()), None)
                name = nxt.group(1) if nxt else "(함수 없음)"
                if c.group(2) in commented:
                    dup.append(c.group(2))
                commented[c.group(2)] = (c.group(1), name, path.name)
    return defs, commented, dup


def check_format_and_duplicates():
    """ID 형식과 중복 문제를 모아 돌려준다."""
    problems, seen_f, seen_t = [], set(), set()
    for fid, _name, _code, tests, _ref in read_map():
        fm = FEATURE_ID.match(fid)
        if not fm:
            problems.append(f"기능 ID 형식이 틀림: {fid}")
        if fid in seen_f:
            problems.append(f"기능 ID 중복: {fid}")
        seen_f.add(fid)
        for tid, name in tests:
            tm = TEST_ID.match(tid)
            if not tm:
                problems.append(f"테스트 ID 형식이 틀림: {tid} ({fid})")
            elif fm and (tm.group(1), tm.group(2)) != fm.groups():
                problems.append(f"테스트 ID {tid}의 도메인 · 번호가 기능 ID {fid}와 다름")
            if tid in seen_t:
                problems.append(f"테스트 ID 중복: {tid}")
            seen_t.add(tid)
            if not name:
                problems.append(f"테스트 ID {tid}에 테스트 이름이 없음 ({fid})")
    return problems


def check_map_vs_tests(domains):
    """매핑과 테스트 주석이 어긋난 곳을 모아 돌려준다. domains: 이 검사가 맡는 도메인 이름들."""
    problems = []
    defs, commented, dup = read_test_files()
    problems += [f"테스트 주석의 테스트 ID 중복: {t}" for t in dup]
    mapped = {}
    for fid, _n, _c, tests, _r in read_map():
        domain = FEATURE_ID.match(fid).group(1) if FEATURE_ID.match(fid) else None
        if domain not in domains:
            continue
        for tid, name in tests:  # 테스트 칸이 빈 행은 tests가 비어 건너뛰어진다
            mapped[tid] = (fid, name)
            found = commented.get(tid)
            if found:
                if found[0] != fid:
                    problems.append(f"{tid}: 주석의 기능 ID({found[0]})가 매핑({fid})과 다름 [{found[2]}]")
                if found[1] != name:
                    problems.append(f"{tid}: 주석 아래 함수({found[1]})가 매핑의 이름({name})과 다름 [{found[2]}]")
            elif name not in defs:
                problems.append(f"{tid}: 매핑의 테스트 {name}이(가) 어느 테스트 파일에도 없음")
            elif not defs[name].startswith("test_1_"):
                problems.append(f"{tid}: {defs[name]}의 {name} 위에 ID 주석이 없음")
    for tid, (fid, name, filename) in commented.items():
        m = TEST_ID.match(tid)
        if not m or m.group(1) not in domains:
            continue
        if tid not in mapped:
            problems.append(f"{tid}: 테스트 주석({filename}의 {name})이 매핑에 없음")
    return problems
