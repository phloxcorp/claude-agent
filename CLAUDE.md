# CLAUDE.md

이 문서는 Claude가 이 코드베이스를 이해하고 작업하는 데 필요한 가이드입니다.

## 프로젝트 개요

Claude Code와 유사한 LLM 기반 CLI 에이전트입니다. 사용자의 자연어 요청을 받아 파일 시스템을 탐색하고, 코드를 읽고, 수정할 수 있습니다.

## 아키텍처

### 핵심 컴포넌트

1. **Agent** (`agent.py`)
   - 메인 에이전트 루프 구현
   - `process_user_input()`: 사용자 입력을 받아 tool_use 응답 처리
   - `ConversationState`: 대화 히스토리 관리

2. **ClaudeClient** (`client.py`)
   - Anthropic SDK 래핑
   - `create_message()`: API 호출 추상화

3. **ToolRegistry** (`tools/__init__.py`)
   - 도구 등록/조회/실행 관리
   - `get_all_definitions()`: Anthropic API 형식으로 도구 정의 반환
   - `execute(name, **kwargs)`: 이름으로 도구 실행

4. **BaseTool** (`tools/base.py`)
   - 모든 도구의 추상 기본 클래스
   - 필수 속성: `name`, `description`, `input_schema`
   - 필수 메서드: `execute(**kwargs) -> ToolResult`

### 에이전트 루프 흐름

```
사용자 입력
    ↓
Agent.process_user_input()
    ↓
Claude API 호출 (tools 포함)
    ↓
응답 처리
    ├── text → 출력 후 종료
    └── tool_use → 도구 실행 → tool_result 추가 → 재호출
```

## 코드 컨벤션

### 타입 힌트
- Python 3.9 호환을 위해 `from __future__ import annotations` 사용
- `X | None` 형식의 Union 타입 사용 가능

### 도구 구현 패턴

새 도구 추가 시:

```python
# tools/new_tool.py
from __future__ import annotations
from .base import BaseTool, ToolResult

class NewTool(BaseTool):
    @property
    def name(self) -> str:
        return "tool_name"

    @property
    def description(self) -> str:
        return "도구 설명"

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "param": {"type": "string", "description": "파라미터 설명"}
            },
            "required": ["param"]
        }

    def execute(self, param: str, **kwargs: Any) -> ToolResult:
        try:
            # 로직 구현
            return ToolResult(success=True, output="결과")
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))
```

그 후 `tools/__init__.py`에 등록:
```python
from .new_tool import NewTool
# _register_default_tools()에 추가
```

### 에러 처리

- 모든 도구는 예외를 직접 발생시키지 않고 `ToolResult`로 반환
- `success=False`일 때 `error` 필드에 에러 메시지 포함

## 주요 파일

| 파일 | 역할 |
|------|------|
| `cli.py` | REPL 루프, 사용자 명령어 처리 |
| `agent.py` | 에이전트 루프, 대화 상태 관리 |
| `client.py` | Anthropic API 호출 |
| `config.py` | 환경변수 로드, 시스템 프롬프트 |
| `tools/base.py` | BaseTool, ToolResult 정의 |
| `tools/__init__.py` | ToolRegistry, 도구 등록 |

## 실행 방법

```bash
# 환경변수 설정
export ANTHROPIC_API_KEY="your-key"

# 실행
python -m src.claude_agent
```

## 테스트 방법

```bash
# 도구 테스트
python -c "
from src.claude_agent.tools import ToolRegistry
tr = ToolRegistry()
print(tr.execute('ls', path='.'))
"
```

## 주의사항

- `bash` 도구는 위험한 명령어 패턴을 차단함 (`rm -rf /` 등)
- 파일 수정 전 항상 `cat`으로 내용 확인 권장
- `write` 도구는 기존 파일 덮어쓰기 방지 (overwrite=True 필요)
