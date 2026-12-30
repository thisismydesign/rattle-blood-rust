use std::sync::Arc;

use axum::extract::{Path, State};
use axum::http::StatusCode;
use axum::routing::{get, post};
use axum::{Json, Router};
use serde::{Deserialize, Serialize};
use sqlx::postgres::{PgPool, PgPoolOptions};

#[derive(Clone, Serialize)]
struct Product {
    id: i64,
    name: String,
    cents: i64,
    stock: i64,
    tags: Vec<String>,
}

#[derive(Serialize, sqlx::FromRow)]
struct Stored {
    id: i64,
    name: String,
    cents: i64,
    stock: i64,
}

#[derive(Deserialize)]
struct Order {
    customer: String,
    items: Vec<Item>,
}

#[derive(Deserialize)]
struct Item {
    product: i64,
    quantity: i64,
}

#[derive(Serialize)]
struct Receipt {
    customer: String,
    items: usize,
    cents: i64,
}

struct Shop {
    products: Vec<Product>,
    database: PgPool,
}

impl Shop {
    fn find(&self, id: i64) -> Result<&Product, StatusCode> {
        self.products.iter().find(|product| product.id == id).ok_or(StatusCode::NOT_FOUND)
    }
}

async fn list(State(shop): State<Arc<Shop>>) -> Json<Vec<Product>> {
    Json(shop.products.clone())
}

async fn one(State(shop): State<Arc<Shop>>, Path(id): Path<i64>) -> Result<Json<Product>, StatusCode> {
    Ok(Json(shop.find(id)?.clone()))
}

async fn order(State(shop): State<Arc<Shop>>, Json(order): Json<Order>) -> Result<Json<Receipt>, StatusCode> {
    let mut cents = 0;
    for item in &order.items {
        cents += shop.find(item.product)?.cents * item.quantity;
    }
    Ok(Json(Receipt { customer: order.customer, items: order.items.len(), cents }))
}

async fn stored(State(shop): State<Arc<Shop>>) -> Result<Json<Vec<Stored>>, StatusCode> {
    sqlx::query_as("SELECT id, name, cents, stock FROM products WHERE stock > $1 ORDER BY id LIMIT 20")
        .bind(0i64)
        .fetch_all(&shop.database)
        .await
        .map(Json)
        .map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)
}

#[tokio::main(flavor = "current_thread")]
async fn main() {
    let port = std::env::args().nth(1).unwrap();
    let products = (1..=100)
        .map(|id| Product {
            id,
            name: format!("Product {id}"),
            cents: 100 + id * 37,
            stock: id * 7 % 50,
            tags: vec!["home".to_string(), "sale".to_string()],
        })
        .collect();
    let options = PgPoolOptions::new().max_connections(1);
    let database = options.connect("postgres://bench@127.0.0.1:55432/bench").await.unwrap();
    let app = Router::new()
        .route("/products", get(list))
        .route("/products/{id}", get(one))
        .route("/orders", post(order))
        .route("/stored", get(stored))
        .with_state(Arc::new(Shop { products, database }));
    let listener = tokio::net::TcpListener::bind(format!("127.0.0.1:{port}")).await.unwrap();
    axum::serve(listener, app).await.unwrap();
}
