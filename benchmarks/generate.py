"""Writes the same program in Rust, Blood and Rattle.

    python3 benchmarks/generate.py small /tmp/small

Rust and Rattle share one source: Rattle compiles it in its Rust dialect.
"""

import sys
from pathlib import Path

# Modules in the program. Each one is about 145 lines.
SIZES = {"small": 10, "medium": 100, "large": 1000}
STEPS = 12  # small functions in each module

LEAF = "leaf"  # change one function that nothing else depends on
SHARED = "shared"  # change one function that every module calls


def constants(module, step):
    return 1_000_003 + module * 7919 + step * 104_729, 17 + (module + step) % 13


def rust_shared(edit):
    return f"""pub fn mix(a: u64, b: u64) -> u64 {{
    let x = a.wrapping_mul(6364136223846793005).wrapping_add(b);
    (x ^ (x >> 29)).wrapping_add({1 + edit})
}}
"""


def rust_module(m, edit):
    steps = ""
    for s in range(STEPS):
        add, shift = constants(m, s)
        steps += f"""
fn step{s}(x: u64) -> u64 {{
    let a = x.wrapping_add({add});
    let b = a ^ (a >> {shift});
    b.wrapping_mul({add * 2 + 1})
}}
"""
    calls = "\n".join(f"    x = step{s}(x);" for s in range(STEPS))
    return f"""use crate::shared;

#[derive(Clone, Copy)]
pub enum Size {{
    Small,
    Medium {{ weight: u64 }},
    Large {{ weight: u64, extra: u64 }},
}}

pub struct Item {{
    pub id: u64,
    pub name: String,
    pub size: Size,
}}

pub fn weight(size: Size) -> u64 {{
    match size {{
        Size::Small => {1 + edit},
        Size::Medium {{ weight }} => weight,
        Size::Large {{ weight, extra }} => weight.wrapping_add(extra),
    }}
}}

pub fn make(count: u64) -> Vec<Item> {{
    let mut items = Vec::new();
    for id in 0..count {{
        let size = if id % 3 == 0 {{
            Size::Small
        }} else if id % 3 == 1 {{
            Size::Medium {{ weight: id }}
        }} else {{
            Size::Large {{ weight: id, extra: {m} }}
        }};
        items.push(Item {{ id, name: format!("item-{{id}}"), size }});
    }}
    items
}}

pub fn total(items: &[Item]) -> u64 {{
    let mut sum: u64 = 0;
    for item in items {{
        sum = shared::mix(sum, item.id.wrapping_add(weight(item.size)));
        sum = sum.wrapping_add(item.name.len() as u64);
    }}
    sum
}}
{steps}
pub fn run(seed: u64) -> u64 {{
    let mut x = seed;
{calls}
    x ^ total(&make(9))
}}

#[cfg(test)]
mod tests {{
    #[test]
    fn makes_every_item() {{
        assert!(super::make(9).len() == 9);
    }}
}}
"""


def rust_main(modules):
    mods = "\n".join(f"mod m{m:04};" for m in range(modules))
    calls = "\n".join(f"    x = m{m:04}::run(x);" for m in range(modules))
    return f"""#![cfg_attr(rattle, dialect(Rust))]

mod shared;
{mods}

fn main() {{
    let mut x: u64 = 7;
{calls}
    println!("{{}}", x);
}}
"""


def blood_shared(edit):
    return f"""namespace app.shared

pub fn mix(a: u64, b: u64) -> u64 {{
    let x = a.wrapping_mul(6364136223846793005).wrapping_add(b)
    (x ^ (x >> 29)).wrapping_add({1 + edit})
}}
"""


def blood_module(m, edit):
    steps = ""
    for s in range(STEPS):
        add, shift = constants(m, s)
        steps += f"""
priv fn step{s}(x: u64) -> u64 {{
    let a = x.wrapping_add({add})
    let b = a ^ (a >> {shift})
    b.wrapping_mul({add * 2 + 1})
}}
"""
    calls = "\n".join(f"    x = step{s}(x)" for s in range(STEPS))
    return f"""namespace app.m{m:04}

@derive(Copy)
pub enum Size {{
    Small
    Medium {{ weight: u64 }}
    Large {{ weight: u64, extra: u64 }}
}}

pub struct Item {{
    pub id: u64
    pub name: str
    pub size: Size
}}

pub fn weight(size: Size) -> u64 {{
    match size {{
        .Small => {1 + edit}
        .Medium {{ weight }} => weight
        .Large {{ weight, extra }} => weight.wrapping_add(extra)
    }}
}}

pub fn make(count: u64) -> Vec<Item> {{
    let items: Vec<Item> = []
    for id in 0..count {{
        let size: Size = if id % 3 == 0 {{
            .Small
        }} else if id % 3 == 1 {{
            .Medium {{ weight: id }}
        }} else {{
            .Large {{ weight: id, extra: {m} }}
        }}
        items.push(Item {{ id: id, name: "item-$id", size: size }})
    }}
    items
}}

pub fn total(items: [Item]) -> u64 {{
    let sum: u64 = 0
    for item in items {{
        sum = app.shared.mix(sum, item.id.wrapping_add(weight(item.size)))
        sum = sum.wrapping_add(item.name.len())
    }}
    sum
}}
{steps}
pub fn run(seed: u64) -> u64 {{
    let x = seed
{calls}
    x ^ total(make(9))
}}

test "makes every item" {{ assert make(9).len() == 9 }}
"""


def blood_main(modules):
    calls = "\n".join(f"    x = app.m{m:04}.run(x)" for m in range(modules))
    return f"""namespace app

pub fn main() fails {{ std.sys.IoError }} {{
    let x: u64 = 7
{calls}
    provide {{ std.sys.Host }} {{ std.sys.Stdio.write_out("$x\\n")? }}
}}
"""


CARGO = """[package]
name = "app"
version = "0.1.0"
edition = "2021"

# Blood and Rattle dev builds have no debug info, so Rust's is off too.
[profile.dev]
debug = false

[lints.rust]
unexpected_cfgs = { level = "allow" }

[workspace]
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def edit(root, kind, value):
    """Changes one line in every language. Value 0 is the original program."""
    if kind == LEAF:
        write(root / "rust/src/m0000.rs", rust_module(0, value))
        write(root / "blood/m0000.blood", blood_module(0, value))
    elif kind == SHARED:
        write(root / "rust/src/shared.rs", rust_shared(value))
        write(root / "blood/shared.blood", blood_shared(value))
    else:
        raise ValueError(kind)


def generate(root, modules):
    write(root / "rust/Cargo.toml", CARGO)
    write(root / "rust/src/main.rs", rust_main(modules))
    write(root / "blood/package.blood", 'Package {\n    name: "app"\n    entry: "app.main"\n}\n')
    write(root / "blood/main.blood", blood_main(modules))
    for m in range(1, modules):
        write(root / f"rust/src/m{m:04}.rs", rust_module(m, 0))
        write(root / f"blood/m{m:04}.blood", blood_module(m, 0))
    edit(root, LEAF, 0)
    edit(root, SHARED, 0)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in SIZES:
        sys.exit(f"usage: generate.py {'|'.join(SIZES)} FOLDER")
    generate(Path(sys.argv[2]), SIZES[sys.argv[1]])
