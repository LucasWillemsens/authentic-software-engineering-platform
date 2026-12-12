#!/usr/bin/env python3
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCAFFOLDING_REPO = Path(os.environ.get("MMM_SCAFFOLDING_REPO") or REPO_ROOT).expanduser()
ROADMAP_DIR = SCAFFOLDING_REPO / "roadmap"
DONE_DIR = SCAFFOLDING_REPO / "done"
GAME_REPO = Path(os.environ.get("MMM_GAME_REPO") or REPO_ROOT.parent / "magical-masters").expanduser()
README_PATH = GAME_REPO / "README.md"

def kebab_to_title(name):
    return name.replace("-", " ").title()


def read_first_paragraph(path):
    desc_file = path / "description.txt"
    if not desc_file.exists():
        return None
    content = desc_file.read_text().strip()
    paragraphs = content.split("\n\n")
    return paragraphs[0].strip()


def read_full_description(path):
    desc_file = path / "description.txt"
    if not desc_file.exists():
        return None
    return desc_file.read_text().strip()


def get_children(path):
    return sorted(
        item
        for item in path.iterdir()
        if item.is_dir() and not item.name.startswith(".")
    )


def build_tree(base_dir):
    result = {}
    for item in base_dir.iterdir():
        if item.is_dir() and not item.name.startswith("."):
            result[item.name] = build_node(item, base_dir)
    return result


def build_node(path, base_dir):
    rel_path = str(path.relative_to(base_dir))
    children_dirs = get_children(path)
    desc = read_first_paragraph(path)

    if not children_dirs:
        return {"type": "leaf", "name": path.name, "rel_path": rel_path, "description": desc}
    else:
        children = {}
        for child in children_dirs:
            children[child.name] = build_node(child, base_dir)
        return {
            "type": "category",
            "name": path.name,
            "rel_path": rel_path,
            "description": desc,
            "children": children,
        }


def merge_trees(roadmap_tree, done_tree, leaf_map=None):
    merged = dict(roadmap_tree)
    for name, node in done_tree.items():
        if name not in merged:
            if leaf_map and node["type"] == "leaf" and name in leaf_map:
                continue
            merged[name] = node
        elif merged[name]["type"] == "category" and node["type"] == "category":
            merged[name]["children"] = merge_trees(
                merged[name].get("children", {}), node.get("children", {})
            )
    return merged


def collect_item_paths(tree, prefix=""):
    paths = {}
    for name, node in tree.items():
        rel = f"{prefix}/{name}" if prefix else name
        paths[rel] = node
        if node["type"] == "category":
            paths.update(collect_item_paths(node.get("children", {}), rel))
    return paths


def status(rel_path, roadmap_set, done_set):
    r = rel_path in roadmap_set
    d = rel_path in done_set
    if r and d:
        return "in_progress"
    elif r:
        return "todo"
    elif d:
        return "done"
    return "unknown"


def render_leaf(name, description, st, done_desc=None):
    checkbox = {"todo": "[ ]", "in_progress": "[~]", "done": "[x]"}[st]
    text = description if description else kebab_to_title(name)
    line = f"- {checkbox} {text}"
    if st == "in_progress" and done_desc:
        note = done_desc.split("\n")[0]
        line += f" _({note})_"
    return line


def render_category(name, node, rset, dset, level=3):
    lines = []
    title = kebab_to_title(name)
    lines.append(f"{'#' * level} {title}")
    lines.append("")

    if node.get("description"):
        lines.append(node["description"])
        lines.append("")

    children = node.get("children", {})
    leaves = sorted(
        (n, c) for n, c in children.items() if c["type"] == "leaf"
    )
    categories = sorted(
        (n, c) for n, c in children.items() if c["type"] == "category"
    )

    for child_name, child_node in leaves:
        st = status(child_node["rel_path"], rset, dset)
        done_desc = DONE_DIR / child_node["rel_path"] / "description.txt"
        done_text = None
        if st == "in_progress" and done_desc.exists():
            done_text = done_desc.read_text().strip()
        lines.append(render_leaf(child_name, child_node["description"], st, done_text))

    for child_name, child_node in categories:
        if lines and lines[-1] != "":
            lines.append("")
        lines.extend(render_category(child_name, child_node, rset, dset, level + 1))

    lines.append("")
    return lines


def render_roadmap_section(merged, rset, dset):
    lines = ["## Roadmap", ""]

    for section_name, node in sorted(merged.items()):
        if node["type"] == "leaf":
            lines.append(f"### {kebab_to_title(section_name)}")
            lines.append("")
            if node.get("description"):
                lines.append(node["description"])
                lines.append("")
        else:
            lines.extend(render_category(section_name, node, rset, dset))

    return "\n".join(lines)


def collect_flat_items(base_dir):
    items = {}
    for root, _dirs, _files in os.walk(base_dir):
        root_path = Path(root)
        rel = str(root_path.relative_to(base_dir))
        if rel == ".":
            continue
        desc_file = root_path / "description.txt"
        if desc_file.exists():
            items[rel] = desc_file.read_text().strip()
    return items


def build_leaf_name_map(tree, prefix=""):
    mapping = {}
    for name, node in tree.items():
        full = f"{prefix}/{name}" if prefix else name
        if node["type"] == "leaf":
            mapping[name] = full
        elif node["type"] == "category":
            mapping.update(build_leaf_name_map(node.get("children", {}), full))
    return mapping


def normalize_done_directory(roadmap_tree):
    if not DONE_DIR.exists():
        return False

    leaf_map = build_leaf_name_map(roadmap_tree)
    moved = False

    for item in sorted(DONE_DIR.iterdir()):
        if not item.is_dir() or item.name.startswith("."):
            continue

        name = item.name
        if name not in leaf_map:
            continue

        target_rel = leaf_map[name]
        target_dir = DONE_DIR / target_rel

        if target_dir.exists():
            continue

        target_dir.parent.mkdir(parents=True, exist_ok=True)
        item.rename(target_dir)
        print(f"  Moved done/{name} -> done/{target_rel}")
        moved = True

    return moved


def normalize_done_set(dset, leaf_map):
    normalized = set()
    roadmap_paths = set(leaf_map.values())
    for done_path in dset:
        if done_path in roadmap_paths:
            normalized.add(done_path)
        else:
            leaf = done_path.rsplit("/", 1)[-1]
            if leaf in leaf_map:
                normalized.add(leaf_map[leaf])
            else:
                normalized.add(done_path)
    return normalized


def update_readme(section_text):
    content = README_PATH.read_text() if README_PATH.exists() else ""
    lines = content.split("\n")
    start = next((i for i, line in enumerate(lines) if line.startswith("## Roadmap")), None)

    if start is None:
        start = len(lines)
        end = start
        lines.append("")
    else:
        end = next(
            (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
            len(lines),
        )

    new_lines = lines[:start] + section_text.split("\n") + lines[end:]
    README_PATH.write_text("\n".join(new_lines))
    return start, end


def main():
    roadmap_tree = build_tree(ROADMAP_DIR)

    normalize_done_directory(roadmap_tree)

    done_tree = build_tree(DONE_DIR) if DONE_DIR.exists() else {}

    rset = set(collect_flat_items(ROADMAP_DIR).keys())
    dset = set(collect_flat_items(DONE_DIR).keys()) if DONE_DIR.exists() else set()

    leaf_map = build_leaf_name_map(roadmap_tree)
    dset = normalize_done_set(dset, leaf_map)

    merged = merge_trees(roadmap_tree, done_tree, leaf_map)
    section = render_roadmap_section(merged, rset, dset)
    s, e = update_readme(section)

    in_progress = len(rset & dset)
    done_only = len(dset - rset)
    todo = len(rset - dset)
    print(f"{README_PATH} updated (lines {s+1}-{e})")
    print(f"  {todo} todo | {in_progress} in progress | {done_only} done")


if __name__ == "__main__":
    main()
