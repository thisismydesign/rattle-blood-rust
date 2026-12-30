use std::fs;

struct Order {
    id: u64,
    date: String,
    customer: String,
    country: String,
    cents: u64,
}

/// Sorts a CSV of orders by country, then date, then id.
pub fn sort_orders(input: &str, output: &str) {
    let text = fs::read_to_string(input).unwrap();
    let mut lines = text.lines();
    let header = lines.next().unwrap();
    let mut orders: Vec<Order> = Vec::new();
    let mut total = 0;
    for line in lines {
        let mut cells = line.split(',');
        let order = Order {
            id: cells.next().unwrap().parse().unwrap(),
            date: cells.next().unwrap().to_string(),
            customer: cells.next().unwrap().to_string(),
            country: cells.next().unwrap().to_string(),
            cents: cells.next().unwrap().parse().unwrap(),
        };
        total += order.cents;
        orders.push(order);
    }
    orders.sort_by(|a, b| a.country.cmp(&b.country).then(a.date.cmp(&b.date)).then(a.id.cmp(&b.id)));
    let mut out = String::new();
    out.push_str(header);
    out.push('\n');
    for order in orders.iter() {
        out.push_str(&order.id.to_string());
        out.push(',');
        out.push_str(&order.date);
        out.push(',');
        out.push_str(&order.customer);
        out.push(',');
        out.push_str(&order.country);
        out.push(',');
        out.push_str(&order.cents.to_string());
        out.push('\n');
    }
    fs::write(output, out).unwrap();
    println!("{} orders, {}", orders.len(), total);
}

fn list(folder: &str, found: &mut Vec<String>) {
    for entry in fs::read_dir(folder).unwrap() {
        let entry = entry.unwrap();
        let path = format!("{}/{}", folder, entry.file_name().to_str().unwrap());
        if entry.file_type().unwrap().is_dir() {
            list(&path, found);
        } else {
            found.push(path);
        }
    }
}

/// Prints every line that has the word in it, from every file in a folder.
pub fn search(folder: &str) {
    let mut paths = Vec::new();
    list(folder, &mut paths);
    paths.sort();
    let mut out = String::new();
    for path in paths.iter() {
        let text = fs::read_to_string(path).unwrap();
        for (number, line) in text.lines().enumerate() {
            if line.contains("timeout") {
                out.push_str(&format!("{}:{}:{}\n", &path[folder.len()..], number + 1, line));
            }
        }
    }
    print!("{out}");
}
