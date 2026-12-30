// Compiled by rustc and, unchanged, by Rattle.
#![cfg_attr(rattle, dialect(Rust))]

use std::collections::HashMap;
use std::thread;

struct Numbers {
    state: u64,
}

impl Numbers {
    fn new() -> Numbers {
        Numbers { state: 88172645463325252 }
    }

    fn next(&mut self) -> u64 {
        let mut x = self.state;
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        self.state = x;
        x
    }
}

fn text() -> u64 {
    let mut numbers = Numbers::new();
    let mut text = String::new();
    for _ in 0..6_000_000 {
        text.push_str("word");
        text.push_str(&(numbers.next() % 50_000).to_string());
        text.push(' ');
    }
    let mut counts: HashMap<String, u64> = HashMap::new();
    for word in text.split(' ') {
        match counts.get_mut(word) {
            Some(count) => *count += 1,
            None => {
                counts.insert(word.to_string(), 1);
            }
        }
    }
    let mut check: u64 = counts.len() as u64;
    for n in 0..50_000u64 {
        let word = format!("word{n}");
        check = check.wrapping_mul(31).wrapping_add(*counts.get(&word).unwrap_or(&0));
    }
    check
}

fn sort() -> u64 {
    let mut numbers = Numbers::new();
    let mut items: Vec<u64> = Vec::new();
    for _ in 0..10_000_000 {
        items.push(numbers.next());
    }
    items.sort_unstable();
    let mut check: u64 = 0;
    for item in items.iter() {
        check = check.wrapping_mul(31).wrapping_add(*item);
    }
    check
}

fn map() -> u64 {
    let mut numbers = Numbers::new();
    let mut map: HashMap<u64, u64> = HashMap::new();
    for n in 0..5_000_000u64 {
        map.insert(numbers.next(), n);
    }
    let mut again = Numbers::new();
    let mut check: u64 = 0;
    for _ in 0..5_000_000 {
        let key = again.next();
        check = check.wrapping_mul(31).wrapping_add(*map.get(&key).unwrap_or(&0));
        if map.contains_key(&(key ^ 1)) {
            check = check.wrapping_add(1);
        }
    }
    check
}

struct Node {
    left: Option<Box<Node>>,
    right: Option<Box<Node>>,
}

fn grow(depth: u32) -> Option<Box<Node>> {
    if depth == 0 {
        return None;
    }
    Some(Box::new(Node { left: grow(depth - 1), right: grow(depth - 1) }))
}

fn count(tree: &Option<Box<Node>>) -> u64 {
    match tree {
        Some(node) => count(&node.left) + count(&node.right) + 1,
        None => 0,
    }
}

fn trees() -> u64 {
    let mut total: u64 = 0;
    for _ in 0..10 {
        total += count(&grow(20));
    }
    total
}

fn matrix() -> u64 {
    let size: usize = 1024;
    let mut numbers = Numbers::new();
    let mut a: Vec<f64> = Vec::new();
    let mut b: Vec<f64> = Vec::new();
    for _ in 0..size * size {
        a.push((numbers.next() % 100) as f64);
        b.push((numbers.next() % 100) as f64);
    }
    let mut out: Vec<f64> = vec![0.0; size * size];
    for i in 0..size {
        for k in 0..size {
            let factor = a[i * size + k];
            let row = &b[k * size..k * size + size];
            let to = &mut out[i * size..i * size + size];
            for j in 0..size {
                to[j] += factor * row[j];
            }
        }
    }
    let mut check: u64 = 0;
    for value in out.iter() {
        check = check.wrapping_mul(31).wrapping_add(*value as u64);
    }
    check
}

fn steps(first: u64, last: u64) -> u64 {
    let mut total: u64 = 0;
    for start in first..last {
        let mut n = start;
        while n != 1 {
            n = if n % 2 == 0 { n / 2 } else { 3 * n + 1 };
            total += 1;
        }
    }
    total
}

fn threads() -> u64 {
    let mut workers = Vec::new();
    for worker in 0..8u64 {
        workers.push(thread::spawn(move || steps(worker * 1_000_000 + 1, worker * 1_000_000 + 1_000_001)));
    }
    let mut total: u64 = 0;
    for worker in workers {
        total += worker.join().unwrap();
    }
    total
}

fn main() {
    let task = std::env::args().nth(1).unwrap_or(String::new());
    let check = match task.as_str() {
        "start" => 0,
        "text" => text(),
        "sort" => sort(),
        "map" => map(),
        "trees" => trees(),
        "matrix" => matrix(),
        "threads" => threads(),
        _ => panic!("start, text, sort, map, trees, matrix or threads"),
    };
    println!("{check}");
}
