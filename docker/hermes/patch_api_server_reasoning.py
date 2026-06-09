from pathlib import Path


TARGET = Path("/opt/hermes/gateway/platforms/api_server.py")


def replace_once(text: str, old: str, new: str) -> str:
    if old not in text:
        raise SystemExit(f"Patch anchor not found:\n{old[:500]}")
    return text.replace(old, new, 1)


text = TARGET.read_text()

text = replace_once(
    text,
    """    async def _run_agent(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]],
        ephemeral_system_prompt: Optional[str] = None,
        session_id: Optional[str] = None,
        stream_delta_callback=None,
        tool_progress_callback=None,
        tool_start_callback=None,
        tool_complete_callback=None,
        agent_ref: Optional[list] = None,
        gateway_session_key: Optional[str] = None,
    ) -> tuple:
""",
    """    async def _run_agent(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]],
        ephemeral_system_prompt: Optional[str] = None,
        session_id: Optional[str] = None,
        stream_delta_callback=None,
        reasoning_callback=None,
        tool_progress_callback=None,
        tool_start_callback=None,
        tool_complete_callback=None,
        agent_ref: Optional[list] = None,
        gateway_session_key: Optional[str] = None,
    ) -> tuple:
""",
)

text = replace_once(
    text,
    """    def _create_agent(
        self,
        ephemeral_system_prompt: Optional[str] = None,
        session_id: Optional[str] = None,
        stream_delta_callback=None,
        tool_progress_callback=None,
        tool_start_callback=None,
        tool_complete_callback=None,
        gateway_session_key: Optional[str] = None,
    ) -> Any:
""",
    """    def _create_agent(
        self,
        ephemeral_system_prompt: Optional[str] = None,
        session_id: Optional[str] = None,
        stream_delta_callback=None,
        reasoning_callback=None,
        tool_progress_callback=None,
        tool_start_callback=None,
        tool_complete_callback=None,
        gateway_session_key: Optional[str] = None,
    ) -> Any:
""",
)

text = replace_once(
    text,
    """            stream_delta_callback=stream_delta_callback,
            tool_progress_callback=tool_progress_callback,
            tool_start_callback=tool_start_callback,
            tool_complete_callback=tool_complete_callback,
            session_db=self._ensure_session_db(),
""",
    """            stream_delta_callback=stream_delta_callback,
            reasoning_callback=reasoning_callback,
            tool_progress_callback=tool_progress_callback,
            tool_start_callback=tool_start_callback,
            tool_complete_callback=tool_complete_callback,
            session_db=self._ensure_session_db(),
""",
)

text = replace_once(
    text,
    """                    stream_delta_callback=stream_delta_callback,
                    tool_progress_callback=tool_progress_callback,
                    tool_start_callback=tool_start_callback,
                    tool_complete_callback=tool_complete_callback,
                    gateway_session_key=gateway_session_key,
                )
""",
    """                    stream_delta_callback=stream_delta_callback,
                    reasoning_callback=reasoning_callback,
                    tool_progress_callback=tool_progress_callback,
                    tool_start_callback=tool_start_callback,
                    tool_complete_callback=tool_complete_callback,
                    gateway_session_key=gateway_session_key,
                )
""",
)

text = replace_once(
    text,
    """    @staticmethod
    def _extract_output_items(result: Dict[str, Any], start_index: int = 0) -> List[Dict[str, Any]]:
""",
    """    @staticmethod
    def _result_reasoning_content(result: Dict[str, Any]) -> Optional[str]:
        if not isinstance(result, dict):
            return None

        def _summary_from_reasoning_items(value: Any) -> Optional[str]:
            if isinstance(value, str):
                try:
                    value = json.loads(value)
                except Exception:
                    return None
            if isinstance(value, dict):
                value = [value]
            if not isinstance(value, list):
                return None

            parts = []
            for item in value:
                if not isinstance(item, dict):
                    continue
                summary = item.get("summary")
                if not isinstance(summary, list):
                    continue
                for part in summary:
                    if not isinstance(part, dict):
                        continue
                    text = part.get("text")
                    if isinstance(text, str) and text.strip():
                        parts.append(text.strip())
            if parts:
                return "\\n\\n".join(parts)
            return None

        for key in ("last_reasoning", "reasoning_content", "reasoning"):
            value = result.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        value = _summary_from_reasoning_items(result.get("codex_reasoning_items"))
        if value:
            return value
        messages = result.get("messages")
        if isinstance(messages, list):
            for msg in reversed(messages):
                if not isinstance(msg, dict) or msg.get("role") != "assistant":
                    continue
                for key in ("reasoning_content", "reasoning"):
                    value = msg.get(key)
                    if isinstance(value, str) and value.strip():
                        return value.strip()
                value = _summary_from_reasoning_items(msg.get("codex_reasoning_items"))
                if value:
                    return value
        return None

    @staticmethod
    def _extract_output_items(result: Dict[str, Any], start_index: int = 0) -> List[Dict[str, Any]]:
""",
)

text = replace_once(
    text,
    """        items.append({
            "type": "message",
            "role": "assistant",
            "content": [
                {
                    "type": "output_text",
                    "text": final,
                }
            ],
        })
""",
    """        reasoning = ApiServerAdapter._result_reasoning_content(result)
        if reasoning:
            items.append({
                "type": "reasoning",
                "summary": [{"type": "summary_text", "text": reasoning}],
                "status": "completed",
            })

        items.append({
            "type": "message",
            "role": "assistant",
            "content": [
                {
                    "type": "output_text",
                    "text": final,
                }
            ],
        })
""",
)

text = replace_once(
    text,
    """            def _on_delta(delta):
                # Filter out None — the agent fires stream_delta_callback(None)
                # to signal the CLI display to close its response box before
                # tool execution, but the SSE writer uses None as end-of-stream
                # sentinel.  Forwarding it would prematurely close the HTTP
                # response, causing Open WebUI (and similar frontends) to miss
                # the final answer after tool calls.  The SSE loop detects
                # completion via agent_task.done() instead.
                if delta is not None:
                    _stream_q.put(delta)
""",
    """            def _on_delta(delta):
                # Filter out None — the agent fires stream_delta_callback(None)
                # to signal the CLI display to close its response box before
                # tool execution, but the SSE writer uses None as end-of-stream
                # sentinel.  Forwarding it would prematurely close the HTTP
                # response, causing Open WebUI (and similar frontends) to miss
                # the final answer after tool calls.  The SSE loop detects
                # completion via agent_task.done() instead.
                if delta is not None:
                    _stream_q.put(delta)

            def _on_reasoning(delta):
                if delta:
                    _stream_q.put(("__reasoning__", str(delta)))
""",
)

text = replace_once(
    text,
    """                stream_delta_callback=_on_delta,
                tool_start_callback=_on_tool_start,
                tool_complete_callback=_on_tool_complete,
""",
    """                stream_delta_callback=_on_delta,
                reasoning_callback=_on_reasoning,
                tool_start_callback=_on_tool_start,
                tool_complete_callback=_on_tool_complete,
""",
)

text = replace_once(
    text,
    """                if isinstance(item, tuple) and len(item) == 2 and item[0] == "__tool_progress__":
                    event_data = json.dumps(item[1])
                    await response.write(
                        f"event: hermes.tool.progress\\ndata: {event_data}\\n\\n".encode()
                    )
                else:
                    content_chunk = {
                        "id": completion_id, "object": "chat.completion.chunk",
                        "created": created, "model": model,
                        "choices": [{"index": 0, "delta": {"content": item}, "finish_reason": None}],
                    }
                    await response.write(f"data: {json.dumps(content_chunk)}\\n\\n".encode())
""",
    """                if isinstance(item, tuple) and len(item) == 2 and item[0] == "__tool_progress__":
                    event_data = json.dumps(item[1])
                    await response.write(
                        f"event: hermes.tool.progress\\ndata: {event_data}\\n\\n".encode()
                    )
                elif isinstance(item, tuple) and len(item) == 2 and item[0] == "__reasoning__":
                    reasoning_chunk = {
                        "id": completion_id, "object": "chat.completion.chunk",
                        "created": created, "model": model,
                        "choices": [{"index": 0, "delta": {"reasoning_content": item[1]}, "finish_reason": None}],
                    }
                    await response.write(f"data: {json.dumps(reasoning_chunk)}\\n\\n".encode())
                else:
                    content_chunk = {
                        "id": completion_id, "object": "chat.completion.chunk",
                        "created": created, "model": model,
                        "choices": [{"index": 0, "delta": {"content": item}, "finish_reason": None}],
                    }
                    await response.write(f"data: {json.dumps(content_chunk)}\\n\\n".encode())
""",
)

text = replace_once(
    text,
    """        response_data = {
            "id": completion_id,
            "object": "chat.completion",
            "created": created,
            "model": model_name,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": final_response,
                    },
                    "finish_reason": finish_reason,
                }
            ],
            "usage": {
                "prompt_tokens": usage.get("input_tokens", 0),
                "completion_tokens": usage.get("output_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
            },
        }
""",
    """        reasoning_content = self._result_reasoning_content(result)
        assistant_message = {
            "role": "assistant",
            "content": final_response,
        }
        if reasoning_content:
            assistant_message["reasoning_content"] = reasoning_content

        response_data = {
            "id": completion_id,
            "object": "chat.completion",
            "created": created,
            "model": model_name,
            "choices": [
                {
                    "index": 0,
                    "message": assistant_message,
                    "finish_reason": finish_reason,
                }
            ],
            "usage": {
                "prompt_tokens": usage.get("input_tokens", 0),
                "completion_tokens": usage.get("output_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
            },
        }
""",
)

text = replace_once(
    text,
    """            def _on_delta(delta):
                # None from the agent is a CLI box-close signal, not EOS.
                # Forwarding would kill the SSE stream prematurely; the
                # SSE writer detects completion via agent_task.done().
                if delta is not None:
                    _stream_q.put(delta)
""",
    """            def _on_delta(delta):
                # None from the agent is a CLI box-close signal, not EOS.
                # Forwarding would kill the SSE stream prematurely; the
                # SSE writer detects completion via agent_task.done().
                if delta is not None:
                    _stream_q.put(delta)

            def _on_reasoning(delta):
                if delta:
                    _stream_q.put(("__reasoning__", str(delta)))
""",
)

text = replace_once(
    text,
    """                stream_delta_callback=_on_delta,
                tool_progress_callback=_on_tool_progress,
                tool_start_callback=_on_tool_start,
                tool_complete_callback=_on_tool_complete,
""",
    """                stream_delta_callback=_on_delta,
                reasoning_callback=_on_reasoning,
                tool_progress_callback=_on_tool_progress,
                tool_start_callback=_on_tool_start,
                tool_complete_callback=_on_tool_complete,
""",
)

text = replace_once(
    text,
    """                    if tag == "__tool_started__":
                        await _emit_tool_started(payload)
                    elif tag == "__tool_completed__":
                        await _emit_tool_completed(payload)
                elif isinstance(it, str):
""",
    """                    if tag == "__tool_started__":
                        await _emit_tool_started(payload)
                    elif tag == "__tool_completed__":
                        await _emit_tool_completed(payload)
                    elif tag == "__reasoning__":
                        if _batch_buf:
                            await _flush_batch()
                        reasoning_text = str(payload or "")
                        if reasoning_text:
                            idx = output_index
                            output_index += 1
                            item = {
                                "id": f"rs_{uuid.uuid4().hex[:24]}",
                                "type": "reasoning",
                                "status": "completed",
                                "summary": [{"type": "summary_text", "text": reasoning_text}],
                            }
                            emitted_items.append({
                                "type": "reasoning",
                                "summary": [{"type": "summary_text", "text": reasoning_text}],
                                "status": "completed",
                            })
                            await _write_event("response.output_item.added", {
                                "type": "response.output_item.added",
                                "output_index": idx,
                                "item": item,
                            })
                            await _write_event("response.output_item.done", {
                                "type": "response.output_item.done",
                                "output_index": idx,
                                "item": item,
                            })
                elif isinstance(it, str):
""",
)

TARGET.write_text(text)

