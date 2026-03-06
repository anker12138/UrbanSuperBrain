from __future__ import annotations

from .graph import build_agent_graph


def main() -> None:
    app = build_agent_graph()
    result = app.invoke(
        {
            "user_id": "demo_user",
            "session_id": "demo_session",
            "query": "请分析晚高峰拥堵成因，并结合政策与视频证据给出治理建议。",
        }
    )

    print("=== Intent ===")
    print(result.get("intent"))
    print("\n=== Selected Tools ===")
    print(result.get("selected_tools"))
    print("\n=== Answer ===")
    print(result.get("answer"))
    print("\n=== Compliance ===")
    print(result.get("compliance"))
    print("\n=== Reflection Metrics ===")
    print(result.get("metrics"))


if __name__ == "__main__":
    main()
