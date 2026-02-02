from flask import Flask, render_template, request, jsonify
import re
import traceback
import time
import sys

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/validate', methods=['POST'])
def validate_regex():
    data = request.json
    pattern = data.get('pattern', '')
    test_string = data.get('test_string', '')
    flags_list = data.get('flags', [])

    # 디버깅: 받은 패턴 출력
    print(f"[DEBUG] Received pattern: {repr(pattern)}")
    print(f"[DEBUG] Test string: {repr(test_string)}")

    result = {
        'valid': False,
        'error': None,
        'error_position': None,
        'matches': [],
        'groups': [],
        'pattern_breakdown': [],
        'performance': {}
    }

    if not pattern:
        result['error'] = '정규표현식을 입력해주세요.'
        return jsonify(result)

    # 플래그 설정
    regex_flags = 0
    flag_map = {
        'i': re.IGNORECASE,
        'm': re.MULTILINE,
        's': re.DOTALL,
        'x': re.VERBOSE,
        'a': re.ASCII
    }

    for flag in flags_list:
        if flag in flag_map:
            regex_flags |= flag_map[flag]

    try:
        # 정규표현식 컴파일 시간 측정
        compile_start = time.perf_counter()
        compiled_pattern = re.compile(pattern, regex_flags)
        compile_time = (time.perf_counter() - compile_start) * 1000  # ms로 변환

        result['valid'] = True

        # 패턴 분석
        result['pattern_breakdown'] = analyze_pattern(pattern)

        # 성능 분석
        result['performance'] = analyze_performance(pattern, compiled_pattern, test_string)
        result['performance']['compile_time'] = compile_time

        if test_string:
            # 모든 매치 찾기 및 실행 시간 측정
            match_start = time.perf_counter()
            matches = list(compiled_pattern.finditer(test_string))
            match_time = (time.perf_counter() - match_start) * 1000  # ms로 변환

            result['performance']['match_time'] = match_time
            result['performance']['total_time'] = compile_time + match_time

            if matches:
                match_list = []
                for match in matches:
                    match_info = {
                        'full_match': match.group(0),
                        'start': match.start(),
                        'end': match.end(),
                        'groups': []
                    }

                    # 그룹 정보
                    for i, group in enumerate(match.groups()):
                        if group is not None:
                            match_info['groups'].append({
                                'index': i + 1,
                                'value': group,
                                'start': match.start(i + 1),
                                'end': match.end(i + 1)
                            })

                    # 이름있는 그룹
                    if match.groupdict():
                        match_info['named_groups'] = match.groupdict()

                    match_list.append(match_info)

                result['matches'] = match_list
                result['match_count'] = len(matches)
            else:
                result['match_count'] = 0
                result['no_match_message'] = '매칭되는 문자열이 없습니다.'

    except re.error as e:
        result['valid'] = False
        result['error'] = str(e)

        # 디버깅: 오류 출력
        print(f"[ERROR] Regex error: {e}")
        print(f"[ERROR] Pattern was: {repr(pattern)}")

        # 오류 위치 찾기 (가능한 경우)
        error_msg = str(e)
        if 'position' in error_msg:
            try:
                pos = int(error_msg.split('position')[1].split()[0])
                result['error_position'] = pos
            except:
                pass

        # 일반적인 정규표현식 오류 분석
        result['error_details'] = analyze_error(pattern, error_msg)

    except Exception as e:
        result['valid'] = False
        result['error'] = f'예상치 못한 오류: {str(e)}'
        result['error_traceback'] = traceback.format_exc()

    return jsonify(result)

def analyze_pattern(pattern):
    """패턴을 분석하여 구성 요소 설명"""
    breakdown = []

    # 특수 문자 설명
    special_chars = {
        r'\d': '숫자 (0-9)',
        r'\D': '숫자가 아닌 문자',
        r'\w': '단어 문자 (알파벳, 숫자, _)',
        r'\W': '단어 문자가 아닌 것',
        r'\s': '공백 문자',
        r'\S': '공백이 아닌 문자',
        r'^': '문자열의 시작',
        r'$': '문자열의 끝',
        r'\b': '단어 경계',
        r'\B': '단어 경계가 아닌 위치',
        r'.': '임의의 한 문자 (개행 제외)',
        r'*': '0회 이상 반복',
        r'+': '1회 이상 반복',
        r'?': '0회 또는 1회',
        r'|': 'OR (또는)',
    }

    for char, desc in special_chars.items():
        if char in pattern:
            breakdown.append(f'{char} → {desc}')

    return breakdown

def analyze_error(pattern, error_msg):
    """오류 메시지를 분석하여 상세 설명 제공"""
    details = {
        'message': error_msg,
        'suggestions': []
    }

    # 일반적인 오류 패턴 검사
    if 'unbalanced parenthesis' in error_msg or 'missing )' in error_msg:
        details['suggestions'].append('괄호가 올바르게 닫히지 않았습니다. 여는 괄호와 닫는 괄호의 개수를 확인하세요.')
        open_count = pattern.count('(')
        close_count = pattern.count(')')
        details['suggestions'].append(f'여는 괄호: {open_count}개, 닫는 괄호: {close_count}개')

    if 'bad character range' in error_msg:
        details['suggestions'].append('문자 범위가 잘못되었습니다. [a-z]와 같이 작은 값에서 큰 값으로 범위를 지정하세요.')

    if 'nothing to repeat' in error_msg:
        details['suggestions'].append('반복 연산자(*, +, ?, {})가 잘못 사용되었습니다. 반복할 대상이 있는지 확인하세요.')

    if 'bad escape' in error_msg or 'invalid escape sequence' in error_msg:
        details['suggestions'].append('이스케이프 시퀀스가 잘못되었습니다. 백슬래시(\\) 사용을 확인하세요.')

    if 'unterminated character set' in error_msg:
        details['suggestions'].append('문자 클래스 []가 닫히지 않았습니다.')

    if not details['suggestions']:
        details['suggestions'].append('정규표현식 구문을 다시 확인해주세요.')

    return details

def analyze_performance(pattern, compiled_pattern, test_string=''):
    """패턴의 성능을 분석하여 부하도 지표 계산"""
    performance = {
        'complexity_score': 0,
        'complexity_grade': 'A',
        'complexity_level': '낮음',
        'backtracking_risk': '낮음',
        'risk_score': 0,
        'pattern_length': len(pattern),
        'optimizations': [],
        'warnings': [],
        'metrics': {}
    }

    # 1. 패턴 복잡도 점수 계산
    complexity_score = 0

    # 중첩된 수량자 검사 (catastrophic backtracking 위험)
    nested_quantifiers = re.findall(r'[*+]{2,}|[*+].*[*+].*[*+]', pattern)
    if nested_quantifiers:
        complexity_score += len(nested_quantifiers) * 30
        performance['warnings'].append('⚠️ 중첩된 수량자가 발견되어 캐타스트로픽 백트래킹 위험이 있습니다.')
        performance['backtracking_risk'] = '높음'

    # 탐욕적 수량자 + 백트래킹 패턴
    greedy_patterns = re.findall(r'\.\*|\.\+', pattern)
    if greedy_patterns:
        complexity_score += len(greedy_patterns) * 15
        performance['warnings'].append('⚠️ 탐욕적 수량자(.*, .+)가 사용되어 성능이 저하될 수 있습니다.')

    # 캡처 그룹 수
    capture_groups = pattern.count('(') - pattern.count('(?:')
    if capture_groups > 10:
        complexity_score += (capture_groups - 10) * 5
        performance['warnings'].append(f'⚠️ 캡처 그룹이 {capture_groups}개로 많습니다. 불필요한 그룹은 비캡처 그룹(?:)으로 변경하세요.')
    performance['metrics']['capture_groups'] = capture_groups

    # Alternation (|) 사용
    alternations = pattern.count('|')
    complexity_score += alternations * 3
    performance['metrics']['alternations'] = alternations

    # 백레퍼런스 사용
    backreferences = len(re.findall(r'\\[0-9]', pattern))
    complexity_score += backreferences * 10
    performance['metrics']['backreferences'] = backreferences
    if backreferences > 0:
        performance['warnings'].append('⚠️ 백레퍼런스는 백트래킹을 유발할 수 있습니다.')

    # Lookahead/Lookbehind 사용
    lookarounds = len(re.findall(r'\(\?[=!<]', pattern))
    complexity_score += lookarounds * 8
    performance['metrics']['lookarounds'] = lookarounds

    # 문자 클래스의 복잡도
    char_classes = len(re.findall(r'\[[^\]]+\]', pattern))
    performance['metrics']['char_classes'] = char_classes

    # 패턴 길이
    if len(pattern) > 100:
        complexity_score += (len(pattern) - 100) // 10

    # 2. 위험한 패턴 감지
    dangerous_patterns = [
        (r'\.\*\.\*', '연속된 .* 패턴 - 높은 백트래킹 위험'),
        (r'[*+]{2,}', '연속된 수량자 - 구문 오류 가능성'),
    ]

    for dangerous_pattern, msg in dangerous_patterns:
        try:
            if re.search(dangerous_pattern, pattern):
                complexity_score += 25
                performance['warnings'].append(f'🚨 {msg}')
                performance['backtracking_risk'] = '매우 높음'
        except:
            pass

    # 중첩된 그룹 + 수량자 패턴 검사 (문자열 검색으로)
    if re.search(r'\([^)]+\)[*+]', pattern):
        complexity_score += 25
        performance['warnings'].append('🚨 중첩된 반복 그룹 - 매우 위험!')
        performance['backtracking_risk'] = '매우 높음'

    # 백레퍼런스 사용 검사 (문자열 검색으로)
    if re.search(r'\\[1-9]', pattern):
        complexity_score += 15
        performance['warnings'].append('🚨 백레퍼런스 사용 - 주의 필요')
        if performance['backtracking_risk'] == '낮음':
            performance['backtracking_risk'] = '높음'

    # 3. 최적화 제안
    optimizations = []

    # 비캡처 그룹 제안
    if capture_groups > 3 and '(?:' not in pattern:
        optimizations.append('💡 불필요한 캡처를 비캡처 그룹 (?:...) 으로 변경하면 성능이 향상됩니다.')

    # 탐욕적 -> 게으른 수량자 제안
    if '.*' in pattern or '.+' in pattern:
        if '.*?' not in pattern and '.+?' not in pattern:
            optimizations.append('💡 탐욕적 수량자를 게으른 수량자(.*?, .+?)로 변경하면 불필요한 백트래킹을 줄일 수 있습니다.')

    # 앵커 사용 권장
    if '^' not in pattern and '$' not in pattern:
        optimizations.append('💡 ^, $ 앵커를 사용하면 검색 범위가 제한되어 성능이 향상됩니다.')

    # 특정 문자 클래스 사용 권장
    if '[0-9]' in pattern:
        optimizations.append('💡 [0-9] 대신 \\d를 사용하면 더 간결합니다.')

    if '[a-zA-Z0-9_]' in pattern:
        optimizations.append('💡 [a-zA-Z0-9_] 대신 \\w를 사용하면 더 간결합니다.')

    # Alternation 최적화
    if alternations > 5:
        optimizations.append('💡 많은 alternation(|)은 문자 클래스로 통합하거나 순서를 최적화할 수 있습니다.')

    performance['optimizations'] = optimizations

    # 4. 복잡도 등급 산정
    performance['complexity_score'] = min(complexity_score, 100)

    if complexity_score < 20:
        performance['complexity_grade'] = 'A'
        performance['complexity_level'] = '매우 낮음'
        performance['grade_color'] = '#4caf50'
    elif complexity_score < 40:
        performance['complexity_grade'] = 'B'
        performance['complexity_level'] = '낮음'
        performance['grade_color'] = '#8bc34a'
    elif complexity_score < 60:
        performance['complexity_grade'] = 'C'
        performance['complexity_level'] = '보통'
        performance['grade_color'] = '#ffc107'
    elif complexity_score < 80:
        performance['complexity_grade'] = 'D'
        performance['complexity_level'] = '높음'
        performance['grade_color'] = '#ff9800'
    else:
        performance['complexity_grade'] = 'F'
        performance['complexity_level'] = '매우 높음'
        performance['grade_color'] = '#f44336'

    # 5. 위험도 점수
    risk_score = 0
    if performance['backtracking_risk'] == '매우 높음':
        risk_score = 90
    elif performance['backtracking_risk'] == '높음':
        risk_score = 60
    elif greedy_patterns:
        risk_score = 30
    else:
        risk_score = 10

    performance['risk_score'] = risk_score

    # 6. 메모리 추정 (대략적)
    estimated_memory = len(pattern) * 10 + capture_groups * 100  # bytes
    performance['metrics']['estimated_memory'] = estimated_memory

    return performance

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
