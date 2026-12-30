use std::collections::{HashMap, HashSet};
use std::fs;
use std::thread;

#[derive(Clone, Copy)]
struct Page {
    hits: u64,
    bytes: u64,
}

struct Summary {
    pages: HashMap<String, Page>,
    visitors: HashSet<String>,
    errors: u64,
}

impl Summary {
    fn new() -> Summary {
        Summary { pages: HashMap::new(), visitors: HashSet::new(), errors: 0 }
    }

    fn add_page(&mut self, path: &str, page: Page) {
        match self.pages.get_mut(path) {
            Some(known) => {
                known.hits += page.hits;
                known.bytes += page.bytes;
            }
            None => {
                self.pages.insert(path.to_string(), page);
            }
        }
    }

    fn add_visitor(&mut self, visitor: &str) {
        if !self.visitors.contains(visitor) {
            self.visitors.insert(visitor.to_string());
        }
    }

    fn read(&mut self, file: &str) {
        let text = fs::read_to_string(file).unwrap();
        for line in text.lines() {
            // VISITOR - - [TIME] "GET PATH HTTP/1.1" STATUS BYTES "REFERRER" "BROWSER"
            let mut parts = line.split('"');
            let start = parts.next().unwrap();
            let request = parts.next().unwrap();
            let mut numbers = parts.next().unwrap().trim().split(' ');
            let status: u64 = numbers.next().unwrap().parse().unwrap();
            let bytes: u64 = numbers.next().unwrap().parse().unwrap();
            self.add_visitor(start.split(' ').next().unwrap());
            self.add_page(request.split(' ').nth(1).unwrap(), Page { hits: 1, bytes });
            if status >= 500 {
                self.errors += 1;
            }
        }
    }

    fn merge(&mut self, other: Summary) {
        for (path, page) in other.pages.iter() {
            self.add_page(path, *page);
        }
        for visitor in other.visitors.iter() {
            self.add_visitor(visitor);
        }
        self.errors += other.errors;
    }
}

pub fn report(folder: &str, threads: u64) {
    let mut all = Summary::new();
    if threads == 1 {
        for day in 0..8 {
            all.read(&format!("{folder}/day{day}.log"));
        }
    } else {
        let mut workers = Vec::new();
        for day in 0..threads {
            let file = format!("{folder}/day{day}.log");
            workers.push(thread::spawn(move || {
                let mut summary = Summary::new();
                summary.read(&file);
                summary
            }));
        }
        for worker in workers {
            all.merge(worker.join().unwrap());
        }
    }
    let mut pages: Vec<(&String, &Page)> = all.pages.iter().collect();
    pages.sort_by(|a, b| b.1.hits.cmp(&a.1.hits).then(a.0.cmp(b.0)));
    for (path, page) in pages.iter().take(10) {
        println!("{} {} {}", page.hits, page.bytes, path);
    }
    println!("{} visitors, {} errors", all.visitors.len(), all.errors);
}
