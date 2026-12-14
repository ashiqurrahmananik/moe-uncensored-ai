"""The `moe` command: one entry point for the model, the server and the agent.

    moe setup                  pick a model, download it, plan it, save the config
    moe start                  the chat UI (8790) and the APIs (8000)
    moe stop                   stop the server, release the RAM
    moe status                 is it up, which model, the last turn's speed
    moe agent [folder]         the terminal coding agent (default C:\\clone)
    moe smoke                  live check: code, refusal, system prompt, tok/s
    moe compare                the same weights on the CPU, on Vulkan, timed

`setup`, `start`, `stop` and `status` are handed to the vendored launcher under
`c/`; `agent`, `smoke` and `compare` are this package's own tools and run as
child processes so their output streams untouched.

The launcher and the engine under `c/` are vendored from the upstream
Apache-2.0 project and keep their own internal names; everything a user sees
goes through this package. What is vendored, and why its names remain, is in
`docs/UPSTREAM.md` and `NOTICE`.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAUNCHER = os.path.join(HERE, "c", "coli")
SERVER = ("setup", "start", "stop", "status", "logs", "list")
TOOLS = {"agent": "moe.agent", "smoke": "moe.smoke", "compare": "moe.compare",
         "check": "moe.check"}

HELP = """\
MoE Uncensored AI - an uncensored coding model on your own PC

  moe <command> [options]

  setup      choose a model, download it, plan it, save the run config
  check      check this PC before downloading: RAM, CPU, GPU, disk, which models fit
  start      start the server: chat UI at 8790, OpenAI and Anthropic at 8000
  stop       stop it (and release the RAM)
  status     is it up, which model, how fast the last turn was
  agent      the coding agent in this terminal  (moe agent --help)
  smoke      live check: does it code, does it refuse, how many tok/s
  compare    Vulkan vs CPU on the same weights, timed

  moe agent -w C:\\path\\to\\project         another workspace
  moe start --background --no-ui           the API alone, no browser
  moe setup --model uncensored-coder-q2    force a quant

Every other launcher command works too: `moe chat`, `moe serve`, `moe web`,
`moe plan`, `moe doctor`, `moe logs`, `moe tune`, `moe info`, `moe convert`.
Everything after the command is passed through unchanged.
"""

BLOCKED = {
    "update": "this fork is updated with git, not by the upstream updater: it would\n"
              "  overwrite the patched server. Use `git pull` in the repository.\n",
}


def launcher(argv):
    if not os.path.isfile(LAUNCHER):
        sys.stderr.write(f"the vendored launcher is missing: {LAUNCHER}\n")
        sys.stderr.write("  restore it from the repository (git checkout -- c/coli)\n")
        return 1
    return subprocess.call([sys.executable, LAUNCHER] + argv)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "help"):
        sys.stdout.write(HELP)
        return 0 if argv else 2
    if argv[0] in ("-V", "--version"):
        from moe import __version__
        sys.stdout.write(f"moe {__version__}\n")
        return 0

    command, rest = argv[0], argv[1:]
    if command in BLOCKED:
        sys.stderr.write(BLOCKED[command])
        return 2
    if command in TOOLS:
        return subprocess.call([sys.executable, "-m", TOOLS[command]] + rest, cwd=HERE)
    # everything else is the vendored launcher's: chat, serve, web, plan,
    # doctor, logs, tune, info, convert, list ... `moe X` is `coli X`.
    return launcher([command] + rest)


if __name__ == "__main__":
    sys.exit(main())
