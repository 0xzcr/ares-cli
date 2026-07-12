"""`ares init` — arrow-key wizard for picking models and downloading them."""

import sys
from pathlib import Path

import questionary
from questionary import Style

from .catalog import CATALOG, ROLE_PORTS
from .paths import CONFIG_FILE, save_config
from .system import detect_disk_free_gb, detect_ram_gb

ARES_PROMPT_STYLE = Style(
    [
        ("qmark", "fg:#5f87ff bold"),
        ("question", "bold"),
        ("pointer", "fg:#5f87ff bold"),
        ("highlighted", "fg:#5f87ff bold"),
        ("selected", "fg:#00af5f"),
    ]
)


def ask_choice(prompt, options):
    """Arrow-key select menu. Returns the index of the chosen option."""
    answer = questionary.select(prompt, choices=options, style=ARES_PROMPT_STYLE).ask()
    if answer is None:  # user hit Ctrl+C / Esc
        print("\nAborted.")
        sys.exit(1)
    return options.index(answer)


def ask_confirm(prompt, default=False):
    answer = questionary.confirm(prompt, default=default, style=ARES_PROMPT_STYLE).ask()
    if answer is None:
        print("\nAborted.")
        sys.exit(1)
    return answer


def cmd_init():
    print("---------- ares init ----------\n")
    ram_gb = detect_ram_gb()
    disk_free_gb, disk_total_gb = detect_disk_free_gb()
    print(f"Detected system RAM : {ram_gb if ram_gb else 'unknown'} GB")
    print(f"Free disk space     : {disk_free_gb} GB / {disk_total_gb} GB")
    print(f"Model cache path    : {Path.home() / '.cache' / 'huggingface'}")

    use_case_idx = ask_choice(
        "What do you want ares for?",
        ["Autocomplete only", "Codegen / chat only", "Both (recommended)"],
    )
    roles = {0: ["autocomplete"], 1: ["codegen"], 2: ["autocomplete", "codegen"]}[
        use_case_idx
    ]

    selections = {}
    total_ram_gb = 0.0
    for role in roles:
        candidates = CATALOG[role]
        labels = [
            f"{c['label']}  (~{c['ram_gb']}GB)"
            + ("" if not ram_gb or ram_gb >= c["min_ram"] else "  [tight on your RAM]")
            for c in candidates
        ]
        idx = ask_choice(f"Pick a model for '{role}':", labels)
        chosen = candidates[idx]
        selections[role] = chosen
        total_ram_gb += chosen["ram_gb"]
        print(f"  -> selected {chosen['label']}")

    if ram_gb and total_ram_gb > 0.8 * ram_gb:
        print(
            f"\n⚠ Warning: selected models use ~{total_ram_gb:.1f}GB, "
            f"which is over 80% of your {ram_gb}GB RAM. "
            f"This may cause swapping / slowdowns while other apps are open."
        )
        if not ask_confirm("Continue anyway?", default=False):
            print("Aborted. Re-run `ares init` to choose smaller models.")
            return

    from huggingface_hub import snapshot_download

    for role, model in selections.items():
        print(f"\nDownloading {model['label']} ({model['repo']})...")
        snapshot_download(repo_id=model["repo"])
        print("  ✓ cached")

    config = {
        "roles": {
            role: {"repo": m["repo"], "label": m["label"], "port": ROLE_PORTS[role]}
            for role, m in selections.items()
        }
    }
    save_config(config)
    print(f"\n✓ Config saved to {CONFIG_FILE}")
    print("Run `ares run` to start your coding environment.")
