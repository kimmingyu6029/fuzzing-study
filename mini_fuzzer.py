"""Seed, Mutation, Coverage, Crash를 관찰하는 교육용 미니 퍼저."""

import random
import sys


def target(data: str) -> str:
    """퍼징 대상: age=<정수> 형식의 문자열을 처리한다."""
    if not data.startswith("age="):
        return "형식 오류"

    value = data[4:]
    if len(value) > 12:
        return "너무 긴 입력"

    # 숫자가 아닌 입력으로 발생하는 ValueError 방어
    try:
        age = int(value)
    except ValueError:
        return "숫자가 아님"

    if age < 0:
        return "음수"
    if age > 120:
        return "범위 초과"

    score = 100 / age  # age=0이면 ZeroDivisionError 발생
    return f"정상: {score:.1f}"


def mutate(seed: str) -> str:
    """Seed를 한 가지 방식으로 변형한다."""
    interesting = ["", "0", "-1", "121", "abc", "9" * 20]
    method = random.choice(["replace_value", "delete", "flip", "duplicate"])

    if method == "replace_value":
        return "age=" + random.choice(interesting)
    if method == "delete" and seed:
        index = random.randrange(len(seed))
        return seed[:index] + seed[index + 1 :]
    if method == "flip" and seed:
        index = random.randrange(len(seed))
        replacement = random.choice("0123456789-=abc")
        return seed[:index] + replacement + seed[index + 1 :]
    return seed + seed


def run_with_coverage(test_input: str):
    """target 함수에서 실행된 줄 번호를 수집한다."""
    lines = set()

    def tracer(frame, event, arg):
        if frame.f_code.co_name == "target" and event == "line":
            lines.add(frame.f_lineno)
        return tracer

    sys.settrace(tracer)
    try:
        result = target(test_input)
        return result, lines, None
    except Exception as error:
        # 퍼저 자체가 종료되지 않도록 Crash 후보를 반환한다.
        return None, lines, error
    finally:
        sys.settrace(None)


def main():
    random.seed(7)  # 결과를 재현할 수 있도록 난수 고정
    corpus = ["age=20"]  # 최초 Seed
    total_coverage = set()

    print(f"[SEED] {corpus[0]!r}")

    for iteration in range(1, 101):
        parent = random.choice(corpus)
        test_input = mutate(parent)
        result, coverage, error = run_with_coverage(test_input)

        new_lines = coverage - total_coverage
        if new_lines:
            total_coverage |= coverage
            corpus.append(test_input)
            print(
                f"[NEW COVERAGE] #{iteration:03d} "
                f"input={test_input!r} "
                f"new_lines={sorted(new_lines)} "
                f"result={result!r}"
            )

        if error is not None:
            print(
                f"[CRASH] #{iteration:03d} "
                f"input={test_input!r} "
                f"error={type(error).__name__}: {error}"
            )
            print("\n재현 명령: python mini_fuzzer.py")
            break
    else:
        print("이번 실행에서는 Crash를 발견하지 못했습니다.")

    print(f"총 Coverage 줄 수: {len(total_coverage)}")
    print(f"저장된 Seed 수: {len(corpus)}")


if __name__ == "__main__":
    main()
