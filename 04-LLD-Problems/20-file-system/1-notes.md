# File System

**Phase 4 · Weeks 9–10 — Advanced Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design an in-memory file system.

1. Folders can contain files and other folders.
2. Paths look like `/home/asha/notes.txt`.
3. Operations: create folders, write, append, read, list, move, delete.
4. Find files by name, extension or size.
5. Show the size of any folder.

**Out of scope:** disks and blocks, permissions, links. *(Exercise 3 adds storage limits.)*

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Should `mkdir /a/b/c` create the folders in between? *(Yes, like `mkdir -p`.)*
- What happens when moving onto something that exists? *(An error.)*
- Must search conditions be combined? *(Yes: "larger than 1 MB **and** ending in .log".)*

## Finding the classes

| Class | Responsibility |
|---|---|
| `Node` | Name and parent. The common base |
| `File` | Content and size |
| `Folder` | Children by name |
| `Path` handling | Text → parts, with rules for `.`, `..` and `//` |
| `FileSystem` | The facade: takes paths, finds nodes, does the work |
| `Condition` | Search rules that can be combined |

```mermaid
classDiagram
    Node <|-- File
    Node <|-- Folder
    Folder o-- Node : children
    FileSystem o-- Folder : root
```

This is the **Composite** pattern from Phase 2, now in a complete problem.

## The key decisions

**Children in a dict, by name.** Finding `notes.txt` in a folder of 10,000 files is one step, and two children can't have the same name.

**One method that walks a path.** Every operation begins with "find this node". Write it once, with good errors: *not found*, and *not a folder*.

**Moving needs a check.** `move("/a", "/a/b/c")` would cut the folder off from the tree and create a loop. Refuse to move a folder into itself or below.

**Searching: conditions as objects.** `Extension(".log") & LargerThan(1_000_000)` reads well, and new conditions don't change the search. It's the idea from the Interpreter topic.

**Sizes:** calculating them on demand is simple and always right. If it's called often, each folder can store its size and pass changes up to its parents.

**Check the core:** close this file and explain why `move` needs a special check.

---

## Going deeper

### Follow-ups to expect

- **Permissions:** a check in the path walk, or a protection proxy around `FileSystem`.
- **Links:** a node that refers to another path. Now loops *are* possible, so walks need a limit.
- **Undo:** Command, or a trash folder: deleting is moving.
- **Watching for changes:** Observer.
- **Versions:** keep old contents (Memento).

### Common mistakes

- Working on path texts: `path.startswith("/home/a")` also matches `/home/asha`. Compare parts.
- `isinstance` checks in every operation. Put the behaviour into the nodes.
- Forgetting the root: it can't be deleted, moved or renamed.
- Allowing `/` or an empty text as a name.

### Concurrency

A lock for the whole tree is a good start. Locks per folder allow more at once, but moving needs two of them. Always take them in the same order.

### As a FastAPI service

`GET /files/{path:path}`. If you ever work with real files, resolve the path and check that it's still inside your folder. Otherwise `../../etc/passwd` becomes a security hole.

## Self-check

- [ ] Can I explain where Composite appears here?
- [ ] Can I explain the danger in `move`?
- [ ] Can I combine two search conditions without a new class?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a path-based file system
2. Refactor a search function
3. Build folders with storage limits
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
