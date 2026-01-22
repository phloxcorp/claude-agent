# Claude Agent CLI

Python + Anthropic Claude API를 사용한 LLM 기반 CLI 에이전트입니다. Claude Code와 유사한 방식으로 파일 시스템을 탐색하고, 코드를 읽고, 수정할 수 있습니다.

## 설치

```bash
# 의존성 설치
pip install -r requirements.txt

# 또는 pyproject.toml 사용
pip install -e .
```

## 환경 설정

```bash
# .env 파일 생성
cp .env.example .env

# API 키 설정
export ANTHROPIC_API_KEY="your-api-key"
```

## 실행

```bash
cd /Volumes/ext/agent
python -m src.claude_agent
```

## CLI 명령어

| 명령어 | 설명 |
|--------|------|
| `/help` | 도움말 표시 |
| `/reset` | 대화 기록 초기화 |
| `/exit`, `/quit` | 종료 |

## 사용 가능한 도구

| 도구 | 설명 | 예시 |
|------|------|------|
| `cat` | 파일 내용 읽기 | "pyproject.toml 파일 읽어줘" |
| `ls` | 디렉토리 목록 | "현재 디렉토리 파일 목록 보여줘" |
| `grep` | 패턴 검색 | "src 폴더에서 'def main' 검색해줘" |
| `write` | 새 파일 생성 | "hello.py 파일 만들어줘" |
| `edit` | 파일 수정 | "config.py에서 오타 수정해줘" |
| `bash` | 명령어 실행 | "git status 실행해줘" |

## 사용 예시

```
You: 현재 디렉토리의 파일 목록을 보여줘
Claude: [ls 도구 실행]
Contents of /Volumes/ext/agent:
  src                                       [dir]
  pyproject.toml                                        437B
  requirements.txt                                       39B

You: pyproject.toml 내용을 읽어줘
Claude: [cat 도구 실행]
[파일 내용 출력...]

You: src 폴더에서 "class" 키워드를 검색해줘
Claude: [grep 도구 실행]
Found 15 matches in 8 files...
```

## 프로젝트 구조

```
/Volumes/ext/agent/
├── pyproject.toml          # 프로젝트 설정
├── requirements.txt        # 의존성
├── .env.example           # 환경변수 템플릿
├── README.md              # 이 파일
├── CLAUDE.md              # Claude 가이드
└── src/
    └── claude_agent/
        ├── __init__.py    # 패키지 초기화
        ├── __main__.py    # 모듈 진입점
        ├── cli.py         # REPL CLI 인터페이스
        ├── client.py      # Anthropic API 래퍼
        ├── agent.py       # 메인 에이전트 루프
        ├── config.py      # 설정 관리
        ├── tools/
        │   ├── __init__.py  # ToolRegistry
        │   ├── base.py      # BaseTool 추상 클래스
        │   ├── cat.py       # 파일 읽기
        │   ├── ls.py        # 디렉토리 목록
        │   ├── grep.py      # 패턴 검색
        │   ├── write.py     # 파일 생성
        │   ├── edit.py      # 파일 수정
        │   └── bash.py      # 명령어 실행
        └── utils/
            ├── __init__.py
            └── formatting.py # 터미널 출력 포맷팅
```

## 의존성

- `anthropic>=0.39.0` - Anthropic Claude API SDK
- `python-dotenv>=1.0.0` - 환경변수 관리

## 라이선스

MIT
