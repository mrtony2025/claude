"""
Core Computer Use agent loop.
Sends instructions to Claude Opus, receives tool_use blocks,
executes them via ActionExecutor, feeds results back — until stop_reason == end_turn.
"""
import os
import time
from typing import Any

import anthropic

from .executor import ActionExecutor


COMPUTER_USE_BETA = "computer-use-2025-01-24"
CU_MODEL = "claude-opus-4-7"

COMPUTER_TOOL = {
    "type": "computer_20250124",
    "name": "computer",
    "display_width_px": 1920,
    "display_height_px": 1080,
    "display_number": 1,
}


class ComputerUseAgent:
    """
    Runs a Computer Use agent loop.
    Call .run(instruction, system_prompt) to execute a multi-step task.
    """

    MAX_ITERATIONS = 150

    def __init__(self, api_key: str | None = None, verbose: bool = True):
        self._client = anthropic.Anthropic(api_key=api_key or os.environ["ANTHROPIC_API_KEY"])
        self._executor = ActionExecutor()
        self._verbose = verbose

    def run(
        self,
        instruction: str,
        system_prompt: str,
        context_images: list[str] | None = None,
    ) -> str:
        """
        Run Computer Use loop until Claude signals end_turn or max iterations.
        Returns the final text response from Claude.

        context_images: list of local image paths to include in the first message.
        """
        initial_content: list[dict] = []

        if context_images:
            for img_path in context_images:
                import base64
                from pathlib import Path
                data = base64.standard_b64encode(Path(img_path).read_bytes()).decode()
                suffix = Path(img_path).suffix.lstrip(".").lower()
                media = f"image/{'jpeg' if suffix in ('jpg','jpeg') else suffix}"
                initial_content.append({
                    "type": "image",
                    "source": {"type": "base64", "media_type": media, "data": data},
                })

        initial_content.append({"type": "text", "text": instruction})

        messages: list[dict] = [{"role": "user", "content": initial_content}]
        final_text = ""

        for iteration in range(self.MAX_ITERATIONS):
            if self._verbose:
                print(f"  [CU loop] iteration {iteration + 1}", end="\r", flush=True)

            response = self._client.beta.messages.create(
                model=CU_MODEL,
                max_tokens=4096,
                system=system_prompt,
                tools=[COMPUTER_TOOL],
                messages=messages,
                betas=[COMPUTER_USE_BETA],
            )

            messages.append({"role": "assistant", "content": response.content})

            # Collect text from this turn
            for block in response.content:
                if hasattr(block, "text"):
                    final_text = block.text
                    if self._verbose and block.text.strip():
                        print(f"\n  [Claude] {block.text[:120]}")

            if response.stop_reason == "end_turn":
                break

            if response.stop_reason != "tool_use":
                break

            # Execute all tool_use blocks and collect results
            tool_results: list[dict] = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                action = block.input
                if self._verbose:
                    act_name = action.get("action", "?")
                    coord = action.get("coordinate", "")
                    print(f"\n  [Action] {act_name} {coord}")

                result = self._executor.execute(action)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                })
                time.sleep(0.5)

            messages.append({"role": "user", "content": tool_results})

        if self._verbose:
            print(f"\n  [CU loop] finished after {min(iteration+1, self.MAX_ITERATIONS)} iterations")

        return final_text
