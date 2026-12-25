# Agents and models

List models before changing an Agent model and list Agents before selecting a
`chatbot_id`. Agent updates are partial: send only `model`, `vendor`,
`system_prompt`, or `plugin_ids` that the user asked to change. An empty
`plugin_ids` list unbinds all plugins. Creating an Agent does not implicitly
bind plugins or knowledge bases.

For new selections use a unique, visible, enabled chat model in the same
App. A saved hidden built-in `openai` chat ID with `replacement_model`
uses the replacement at its rate. Show both IDs, preserve the stored choice
and follow the verification and billing rules in `content.md` for Loops.
Never infer replacements for custom providers.
