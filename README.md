# 퍼징 스터디 — 커버리지 가이드 미니 퍼저

퍼징이 입력을 무작위로 던지는 것이 아니라, 커버리지를 보고 유망한 입력을 골라가며 크래시를 찾아가는 과정임을 직접 구현해 확인하는 교육용 프로젝트입니다.

## 무엇을 구현했나

- **시드 변형(Mutation)**: 교체, 삭제, 뒤집기, 복제 네 가지 방식으로 입력을 변형
- **커버리지 측정**: `sys.settrace`로 대상 함수에서 실행된 코드 줄을 추적
- **코퍼스 관리**: 새로운 코드 줄을 실행한 입력만 코퍼스에 저장해 다음 변형의 부모로 사용
- **크래시 탐지**: 예외가 발생하면 퍼저를 종료하지 않고 크래시 후보로 기록
- **재현성**: 난수를 고정해 실행할 때마다 같은 결과를 얻음

대상 함수는 `age=<정수>` 형식의 문자열을 처리하며, `age=0` 입력에서 0으로 나누는 결함을 의도적으로 남겨뒀습니다.

## 실행

```bash
python mini_fuzzer.py
```

실행하면 시드 `age=20`에서 시작해 변형을 거듭하다가, 3번째 입력 `age=00`에서 `ZeroDivisionError` 크래시를 발견합니다.

```text
[SEED] 'age=20'
[NEW COVERAGE] #001 input='age20' ...
[NEW COVERAGE] #002 input='age=abc' ...
[NEW COVERAGE] #003 input='age=00' ...
[CRASH] #003 input='age=00' error=ZeroDivisionError: division by zero
```

## 배운 점

- 커버리지 피드백이 있으면 무작위 입력보다 훨씬 적은 시도로 깊은 코드 경로에 도달할 수 있다
- 크래시를 찾는 것에서 끝나지 않고, 재현 확인과 입력 최소화, 중복 분류 같은 후처리가 이어져야 한다. 그 후처리는 [crash-reproduction-minimization](https://github.com/kimmingyu6029/crash-reproduction-minimization)에서 다룬다

## 한계

실제 퍼저(AFL++, libFuzzer 등)의 바이트 단위 변형, 사전, 병렬 실행, 크래시 저장 같은 기능은 포함하지 않은 학습용 최소 구현입니다.
