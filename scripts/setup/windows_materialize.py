"""Materialize only enabled modules and shared examples without replacing local files."""
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from shared.setup.load_env import load_repo_env
from shared.capabilities.profile import get_capabilities
from shared.capabilities.prompt_dirs import prompt_dirs_for_profile


def copy_missing(source, target):
    if source.is_file() and not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)


def main():
    load_repo_env(ROOT)
    profile = get_capabilities()
    directories = [ROOT / 'config' / 'agent']
    directories += [ROOT / (name + '_bot') / 'config'
                    for name in ('planning', 'knowledge', 'finance') if profile.module(name)]
    for directory in directories:
        for source in directory.glob('*.yaml.example'):
            if source.name.startswith('capabilities.') or '.en.' in source.name or '.ru.' in source.name:
                continue
            copy_missing(source, source.with_suffix(''))
        for source in directory.glob('*.example.yaml'):
            copy_missing(source, source.with_name(source.name.replace('.example.yaml', '.yaml')))
    for relative in prompt_dirs_for_profile():
        directory = ROOT / relative
        for source in directory.glob('*.example.txt'):
            copy_missing(source, source.with_name(source.name.replace('.example.txt', '.txt')))


if __name__ == '__main__':
    main()
