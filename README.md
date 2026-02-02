# PCRE Check - 정규표현식 검증 및 성능 분석 도구

실시간으로 정규표현식(Regular Expression)을 검증하고 성능을 분석하는 웹 기반 도구입니다. Python의 `re` 모듈을 기반으로 하며, 패턴의 복잡도 분석, 위험 패턴 감지, 최적화 제안 등의 기능을 제공합니다.

## 주요 기능

### 1. 실시간 정규표현식 검증
- 정규표현식 패턴의 구문 오류를 실시간으로 검증
- 오류 발생 시 상세한 오류 메시지 및 위치 제공
- 테스트 문자열에 대한 매칭 결과 즉시 확인

### 2. 패턴 성능 분석
- **복잡도 점수**: 패턴의 복잡도를 정량적으로 평가 (0-100점)
- **성능 등급**: A ~ F 등급으로 패턴 성능 평가
- **백트래킹 위험도**: 낮음 / 높음 / 매우 높음으로 분류
- **부하 레벨**: 낮음 / 중간 / 높음 / 매우 높음으로 분류

### 3. 위험한 패턴 감지
다음과 같은 위험 패턴을 자동으로 감지합니다:
- **Catastrophic Backtracking**: `(a+)+b` 같은 중첩된 수량자
- **연속된 탐욕적 수량자**: `.*.*` 패턴
- **과도한 캡처 그룹**: 10개 이상의 캡처 그룹
- **백레퍼런스**: 백트래킹 유발 가능성

### 4. 매칭 결과 시각화
- 매칭된 모든 부분 표시 (위치, 텍스트)
- 캡처 그룹별 결과 표시
- 매칭 개수 카운트

### 5. 패턴 분석 및 설명
정규표현식의 각 구성 요소를 한글로 설명:
- `\d` → 숫자 (0-9)
- `\w` → 단어 문자 (알파벳, 숫자, _)
- `^` → 문자열의 시작
- `$` → 문자열의 끝
- 기타 특수 문자 및 메타문자

### 6. 최적화 제안
패턴 분석 후 다음과 같은 최적화 제안 제공:
- 비캡처 그룹 `(?:...)` 사용 권장
- 탐욕적 수량자를 게으른 수량자로 변경 제안
- 앵커(`^`, `$`) 사용 권장
- 문자 클래스 단순화 제안

### 7. 정규표현식 플래그 지원
다음 플래그를 지원합니다:
- `i` (IGNORECASE): 대소문자 구분 안함
- `m` (MULTILINE): 멀티라인 모드
- `s` (DOTALL): `.`이 개행 문자도 매칭
- `x` (VERBOSE): 가독성을 위한 공백 및 주석 허용
- `a` (ASCII): ASCII 전용 매칭

### 8. 예제 패턴 라이브러리
다양한 카테고리의 예제 패턴 제공:
- 이메일 검증
- 전화번호 형식
- URL 검증
- 날짜/시간 형식
- IP 주소
- 한글 매칭
- 위험한 패턴 예제

## 기술 스택

- **Backend**: Flask (Python 3.x)
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **정규표현식 엔진**: Python `re` 모듈

## 설치 방법

### 1. 저장소 클론

```bash
git clone https://github.com/koang99/pcre_check.git
cd pcre_check
```

### 2. 가상환경 생성 (선택사항)

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 또는
venv\Scripts\activate  # Windows
```

### 3. 의존성 설치

```bash
pip install -r requirements.txt
```

## 사용 방법

### 서버 실행

```bash
python app.py
```

서버가 실행되면 다음 주소로 접속:
```
http://127.0.0.1:5000
```

### 웹 인터페이스 사용

1. **정규표현식 입력**: 상단의 "정규표현식 패턴" 입력란에 패턴 입력
2. **테스트 문자열 입력**: "테스트 문자열" 입력란에 검증할 텍스트 입력
3. **플래그 선택**: 필요한 경우 플래그 체크박스 선택
4. **자동 검증**: 입력과 동시에 실시간으로 검증 결과 표시
5. **예제 사용**: 우측의 예제 버튼을 클릭하여 다양한 패턴 테스트

## API 사용

### POST /validate

정규표현식을 검증하고 분석 결과를 반환합니다.

**요청 예시:**

```bash
curl -X POST http://127.0.0.1:5000/validate \
  -H "Content-Type: application/json" \
  -d '{
    "pattern": "^[a-zA-Z0-9]+@[a-zA-Z0-9]+\\.[a-zA-Z]{2,}$",
    "test_string": "user@example.com",
    "flags": ["i"]
  }'
```

**응답 예시:**

```json
{
  "valid": true,
  "error": null,
  "matches": [
    {
      "full_match": "user@example.com",
      "start": 0,
      "end": 16,
      "groups": []
    }
  ],
  "match_count": 1,
  "pattern_breakdown": [
    "^ → 문자열의 시작",
    "[a-zA-Z0-9]+ → 알파벳이나 숫자가 1번 이상 반복",
    "@ → 문자 @",
    "\\. → 문자 .",
    "$ → 문자열의 끝"
  ],
  "performance": {
    "complexity_score": 15,
    "complexity_grade": "A",
    "complexity_level": "낮음",
    "backtracking_risk": "낮음",
    "pattern_length": 42,
    "optimizations": [],
    "warnings": []
  }
}
```

## 성능 분석 기준

### 복잡도 등급

| 등급 | 점수 | 설명 |
|------|------|------|
| A | 0-20 | 매우 효율적인 패턴 |
| B | 21-40 | 양호한 패턴 |
| C | 41-60 | 보통 수준의 패턴 |
| D | 61-80 | 주의가 필요한 패턴 |
| E | 81-100 | 성능 개선 권장 |
| F | 100+ | 위험한 패턴, 즉시 수정 필요 |

### 복잡도 점수 계산 요소

- 중첩된 수량자: +30점/개
- 탐욕적 수량자 (`.*, .+`): +15점/개
- 과도한 캡처 그룹 (10개 초과): +5점/개
- Alternation (`|`): +3점/개
- 백레퍼런스: +10점/개
- Lookahead/Lookbehind: +8점/개
- 패턴 길이 (100자 초과): +1점/10자

## 위험 패턴 예제

### Catastrophic Backtracking

```regex
(a+)+b
```
입력: `aaaaaaaaaaaaaaac`
→ 지수적으로 증가하는 백트래킹 발생

### 안전한 대안

```regex
a+b
```

## 프로젝트 구조

```
pcre_check/
├── app.py                 # Flask 애플리케이션 메인
├── requirements.txt       # Python 의존성
├── templates/
│   └── index.html        # Flask 템플릿
├── index.html            # 웹 인터페이스 (정적 파일)
├── test_patterns.py      # 테스트 스크립트
├── .gitignore           # Git 제외 설정
└── README.md            # 프로젝트 문서
```

## 주요 함수 설명

### `validate_regex()`
정규표현식 검증 API 엔드포인트. 패턴 컴파일, 매칭 수행, 성능 분석을 총괄합니다.

### `analyze_pattern(pattern)`
정규표현식의 각 구성 요소를 분석하여 한글 설명을 생성합니다.

### `analyze_performance(pattern, compiled_pattern, test_string)`
패턴의 복잡도를 계산하고 위험한 패턴을 감지하며 최적화 제안을 생성합니다.

### `analyze_error(pattern, error_msg)`
정규표현식 오류를 분석하여 상세한 설명과 해결 방법을 제공합니다.

## 버그 수정 내역

### v1.0.1 - 정규표현식 오류 수정
- **문제**: `analyze_performance` 함수에서 위험한 패턴을 검사할 때 잘못된 정규표현식 `r'\(.*\)\1'` 사용
- **증상**: 모든 패턴에서 "invalid group reference 1" 오류 발생
- **해결**:
  - 위험한 패턴 검사 로직을 더 안전한 방식으로 변경
  - Try-except 블록으로 오류 처리 강화
  - 백레퍼런스 검사를 별도 로직으로 분리

## 향후 개선 계획

- [ ] 정규표현식 시각화 (Railroad Diagram)
- [ ] 다양한 정규표현식 엔진 지원 (PCRE, JavaScript, etc.)
- [ ] 패턴 저장 및 공유 기능
- [ ] 성능 벤치마크 비교 기능
- [ ] 더 많은 예제 패턴 추가
- [ ] 다국어 지원 (영어, 일본어 등)

## 기여하기

버그 리포트, 기능 제안, 풀 리퀘스트를 환영합니다!

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 라이센스

This project is licensed under the MIT License.

## 문의

프로젝트 링크: [https://github.com/koang99/pcre_check](https://github.com/koang99/pcre_check)

---

**Made with ❤️ by Claude Sonnet 4.5**
