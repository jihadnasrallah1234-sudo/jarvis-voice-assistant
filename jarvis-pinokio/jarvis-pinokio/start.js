module.exports = {
  run: [
    {
      method: "input",
      params: {
        title: "Configuration Jarvis",
        form: [
          {
            title: "Cle API Anthropic",
            key: "ANTHROPIC_API_KEY",
            description: "Colle ta cle depuis console.anthropic.com (laisse vide si deja definie sur ta machine)"
          }
        ]
      }
    },
    {
      method: "shell.run",
      params: {
        venv: "env",
        env: {
          ANTHROPIC_API_KEY: "{{input.ANTHROPIC_API_KEY}}"
        },
        message: "python jarvis.py"
      }
    }
  ]
}
