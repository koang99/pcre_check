import re

# 모든 예제 패턴 테스트
examples = {
    'simple-word': {
        'pattern': r'^hello$',
        'test': 'hello'
    },
    'digit-pattern': {
        'pattern': r'^\d{3}-\d{4}$',
        'test': '123-4567'
    },
    'email-simple': {
        'pattern': r'^\w+@\w+\.\w+$',
        'test': 'test@example.com'
    },
    'date-pattern': {
        'pattern': r'\d{4}-\d{2}-\d{2}',
        'test': 'Today is 2024-01-15 and tomorrow is 2024-01-16'
    },
    'ip-address': {
        'pattern': r'^(?:\d{1,3}\.){3}\d{1,3}$',
        'test': '192.168.1.1'
    },
    'email-complex': {
        'pattern': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
        'test': 'user.name+tag@example.co.kr'
    },
    'url-pattern': {
        'pattern': r'^(https?://)?(www\.)?[a-zA-Z0-9-]+\.[a-zA-Z]{2,}(/.*)?$',
        'test': 'https://www.example.com/path/to/page'
    },
    'html-tag': {
        'pattern': r'<(\w+)>[^<]*</\1>',
        'test': '<div>Hello World</div>'
    },
    'greedy-pattern': {
        'pattern': r'.*test.*end',
        'test': 'start test middle test end'
    },
    'catastrophic-1': {
        'pattern': r'(a+)+b',
        'test': 'aaaaaaaaaaaaaaaaaac'
    },
    'catastrophic-2': {
        'pattern': r'(a|a)*',
        'test': 'aaaaaaaaaa'
    },
    'multiple-greedy': {
        'pattern': r'.*.*.*test',
        'test': 'this is a test string'
    },
    'nested-groups': {
        'pattern': r'((a+)|(b+))*(c+)',
        'test': 'aaabbbaaaccc'
    },
    'before-optimize': {
        'pattern': r'([0-9]+)-([0-9]+)-([0-9]+)',
        'test': '2024-01-15'
    },
    'after-optimize': {
        'pattern': r'\d+-\d+-\d+',
        'test': '2024-01-15'
    }
}

print("=" * 60)
print("PCRE 패턴 테스트 결과")
print("=" * 60)

for name, data in examples.items():
    try:
        compiled = re.compile(data['pattern'])
        match = compiled.search(data['test'])

        status = "✅ PASS" if match else "⚠️  NO MATCH"
        print(f"\n{name:20} {status}")
        print(f"  패턴: {data['pattern']}")
        if match:
            print(f"  매칭: {match.group(0)}")

    except re.error as e:
        print(f"\n{name:20} ❌ ERROR")
        print(f"  패턴: {data['pattern']}")
        print(f"  오류: {e}")
    except Exception as e:
        print(f"\n{name:20} ❌ EXCEPTION")
        print(f"  오류: {e}")

print("\n" + "=" * 60)
print("테스트 완료")
print("=" * 60)
