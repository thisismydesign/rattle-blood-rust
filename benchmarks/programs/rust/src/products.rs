use std::fs;

#[cfg(feature = "cargo")]
#[derive(serde::Serialize, serde::Deserialize)]
pub struct Product {
    pub id: u64,
    pub name: String,
    pub description: String,
    pub cents: u64,
    pub stock: u64,
    pub tags: Vec<String>,
}

#[cfg(not(feature = "cargo"))]
json::record! {
    pub struct Product {
        pub id: u64,
        pub name: String,
        pub description: String,
        pub cents: u64,
        pub stock: u64,
        pub tags: Vec<String>,
    }
}

#[cfg(feature = "cargo")]
use serde_json as json;

/// Drops products that are out of stock and raises the other prices by 10%.
pub fn reprice(input: &str, output: &str) {
    let text = fs::read_to_string(input).unwrap();
    let mut products: Vec<Product> = json::from_str(&text).ok().unwrap();
    products.retain(|product| product.stock > 0);
    for product in products.iter_mut() {
        product.cents = product.cents * 110 / 100;
    }
    #[cfg(feature = "cargo")]
    let out = json::to_string(&products).unwrap();
    #[cfg(not(feature = "cargo"))]
    let out = json::to_string(&products);
    fs::write(output, out).unwrap();
    println!("{} products", products.len());
}
