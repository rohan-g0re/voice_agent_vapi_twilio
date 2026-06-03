# Provider Notes

## DeepSeek

The backend uses DeepSeek's OpenAI-compatible chat completion API:

- Base URL: `https://api.deepseek.com`
- Endpoint: `/chat/completions`
- Default model: `deepseek-v4-flash`
- Fallback model setting: `deepseek-v4-pro`

The proxy intentionally replaces Vapi placeholder model names such as `gpt-4o` with the configured DeepSeek model, because DeepSeek currently accepts `deepseek-v4-flash` and `deepseek-v4-pro`. The deprecated compatibility model names are avoided.

The proxy whitelists OpenAI-compatible request fields before forwarding so Vapi-only metadata does not break DeepSeek requests. It preserves `messages`, `tools`, `tool_choice`, streaming flags, and normal sampling controls.

## Vapi

Configure Vapi with:

- Custom LLM provider URL pointing at `/api/llm/chat/completions`.
- Function tools with server URLs pointing at the two tool endpoints.
- Assistant, phone-number, or account server URL for end-of-call reports.

Vapi server URLs can be configured at several levels. Function-level tool URLs have the highest priority for function calls, so use those for booking and escalation tools.

## Twilio

Twilio is used in two places:

- Inbound phone number imported into Vapi for the live call path.
- Optional outbound SMS alerts for urgent escalations.

The demo never hard-codes phone numbers. Use environment variables for Twilio credentials, sender, and staff destination.
