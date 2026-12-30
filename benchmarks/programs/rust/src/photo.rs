use std::fs;

/// Adds up five neighbours with the weights 1 4 6 4 1, along a row or a column.
fn blur(from: &[u8], to: &mut [u8], width: usize, height: usize, across: bool) {
    let stride = width * 3;
    for y in 0..height {
        let row = &mut to[y * stride..y * stride + stride];
        if across {
            let line = &from[y * stride..y * stride + stride];
            for x in 0..width {
                let near = [x.saturating_sub(2), x.saturating_sub(1), x, (x + 1).min(width - 1), (x + 2).min(width - 1)];
                for c in 0..3 {
                    row[x * 3 + c] = weigh(
                        line[near[0] * 3 + c], line[near[1] * 3 + c], line[near[2] * 3 + c],
                        line[near[3] * 3 + c], line[near[4] * 3 + c],
                    );
                }
            }
        } else {
            let line = |y: usize| &from[y * stride..y * stride + stride];
            let (a, b, c) = (line(y.saturating_sub(2)), line(y.saturating_sub(1)), line(y));
            let (d, e) = (line((y + 1).min(height - 1)), line((y + 2).min(height - 1)));
            for x in 0..stride {
                row[x] = weigh(a[x], b[x], c[x], d[x], e[x]);
            }
        }
    }
}

fn weigh(a: u8, b: u8, c: u8, d: u8, e: u8) -> u8 {
    ((a as u32 + b as u32 * 4 + c as u32 * 6 + d as u32 * 4 + e as u32 + 8) / 16) as u8
}

/// Blurs a photo a little, so that it doesn't flicker, and shrinks it to a quarter of its width and height.
pub fn thumbnail(input: &str, output: &str) {
    let file = fs::read(input).unwrap();
    // The header is three lines: P6, WIDTH HEIGHT, 255.
    let mut ends = Vec::new();
    for (at, byte) in file.iter().enumerate() {
        if *byte == b'\n' {
            ends.push(at);
            if ends.len() == 3 {
                break;
            }
        }
    }
    let size = std::str::from_utf8(&file[ends[0] + 1..ends[1]]).unwrap();
    let mut sides = size.split(' ');
    let width: usize = sides.next().unwrap().parse().unwrap();
    let height: usize = sides.next().unwrap().parse().unwrap();
    let pixels = &file[ends[2] + 1..];

    let mut across = vec![0u8; width * height * 3];
    blur(pixels, &mut across, width, height, true);
    let mut both = vec![0u8; width * height * 3];
    blur(&across, &mut both, width, height, false);

    let (small_width, small_height) = (width / 4, height / 4);
    let mut out: Vec<u8> = Vec::new();
    out.extend_from_slice(format!("P6\n{small_width} {small_height}\n255\n").as_bytes());
    for y in 0..small_height {
        for x in 0..small_width {
            for c in 0..3 {
                let mut sum: u32 = 0;
                for dy in 0..4 {
                    for dx in 0..4 {
                        sum += both[((y * 4 + dy) * width + x * 4 + dx) * 3 + c] as u32;
                    }
                }
                out.push((sum / 16) as u8);
            }
        }
    }
    fs::write(output, &out).unwrap();
    println!("{small_width} x {small_height}");
}
