// Compiled by rustc and, unchanged, by Rattle. Only the JSON library differs.

mod files;
mod logs;
mod photo;
mod products;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let text = |n: usize| args.get(n).map(|arg| arg.as_str()).unwrap_or("");
    let (task, input, output) = (text(1), text(2), text(3));
    match task {
        "start" => println!("work 1.0"),
        "logs" => logs::report(input, 1),
        "logs-threads" => logs::report(input, 8),
        "csv" => files::sort_orders(input, output),
        "search" => files::search(input),
        "json" => products::reprice(input, output),
        "photo" => photo::thumbnail(input, output),
        _ => panic!("unknown task"),
    }
}
