module.exports = {
  run: [
    {
      method: "shell.run",
      params: {
        venv: "env",
        message: [
          "pip install -r requirements.txt"
        ]
      }
    },
    {
      method: "notify",
      params: {
        html: "Installation terminee. Clique sur 'Lancer Jarvis' pour demarrer."
      }
    }
  ]
}
