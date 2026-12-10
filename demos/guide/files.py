"""The Orbit project shown in the video."""
FILES={
"Cargo.toml":'''\
[package]
name = "orbit"
version = "0.5.0"
edition = "2024"
description = "A pocket-sized solar system for your terminal"

[dependencies]
''',
"README.md":'''\
# Orbit

A pocket-sized solar system for your terminal.

    cargo run

It redraws itself at any size, so give it a
floating window and drag a corner.

## Keys

- `+` / `-` speed time up or down
- `l` toggles labels
- `q` goes home
''',
"src/main.rs":'''\
//! Orbit: a pocket-sized solar system.

use orbit::{Sky, worlds};

fn main() {
    let mut sky = Sky::new();
    for world in worlds::ALL {
        sky.add(world.into());
    }
    loop {
        sky.tick(0.016);
        sky.render();
    }
}
''',
"src/lib.rs":'''\
pub mod comet;
pub mod frame;
pub mod glow;
pub mod planet;
pub mod sky;
pub mod worlds;

pub use sky::Sky;
''',
"src/sky.rs":'''\
//! The night sky, one cell at a time.

use crate::{frame::Frame, planet::Planet};

#[derive(Default)]
pub struct Sky {
    time: f64,
    labels: bool,
    planets: Vec<Planet>,
}

impl Sky {
    /// Draws every planet, with its trail, rings and name.
    pub fn draw(&self, frame: &mut Frame) {
        for p in &self.planets {
            let at = p.position(self.time);
            frame.trail(at, &p.history, p.color);
            frame.glow(at, p.radius * 2.5);
            frame.disc(at, p.radius, p.color);
            if p.rings {
                frame.ring(at, p.radius * 1.8, p.color);
            }
            if self.labels {
                frame.text(at.below(p.radius), p.name);
            }
        }
    }

    pub fn add(&mut self, planet: Planet) {
        self.planets.push(planet);
    }

    pub fn tick(&mut self, dt: f64) {
        self.time += dt;
    }
}
''',
"src/planet.rs":'''\
use std::f64::consts::TAU;

pub struct Planet {
    pub name: &'static str,
    pub radius: f64,
    pub period: f64,
    pub rings: bool,
}

impl Planet {
    /// Where it is, `t` years in.
    pub fn position(&self, t: f64) -> Point {
        let angle = TAU * t / self.period;
        let (sin, cos) = angle.sin_cos();
        Point::new(cos, sin) * self.radius
    }
}
''',
"src/worlds.rs":'''\
//! Everything worth visiting.

/// The planets, and how many other bodies share each orbit.
pub const ALL: [(&str, u32); 9] = [
    ("mercury", 0),
    ("venus", 0),
    ("earth", 0),
    ("mars", 0),
    ("jupiter", 0),
    ("saturn", 0),
    ("uranus", 0),
    ("neptune", 0),
    ("pluto", 2_000), // the Kuiper belt says hello
];
''',
"src/glow.rs":'''\
//! Soft light, for cells that only know hard edges.

/// How bright a cell is, `distance` radii from the middle.
pub fn brightness(distance: f64) -> f64 {
    match distance {
        d if d < 1.0 => 1.0,
        d if d < 2.5 => ((2.5 - d) / 1.5).powi(2),
        _ => 0.0,
    }
}

/// Blends `color` towards the dark.
pub fn blend(color: Rgb, light: f64) -> Rgb {
    let [r, g, b] = color.map(|c| c as f64 * light);
    [r as u8, g as u8, b as u8]
}

#[test]
fn the_dark_stays_dark() {
    assert_eq!(brightness(9.0), 0.0);
}
''',
"src/comet.rs":'''\
//! Visitors.

pub struct Comet {
    pub tail: Vec<Point>,
    pub returns_in: u32,
}

/// See you in 2061.
pub const HALLEY: u32 = 76;
''',
"src/frame.rs":'''\
//! A grid of cells, drawn all at once.

pub struct Frame {
    cells: Vec<Cell>,
    width: usize,
}

impl Frame {
    pub fn disc(&mut self, at: Point, radius: f64, color: Rgb) {
        for cell in self.within(at, radius) {
            cell.color = color;
        }
    }
}
''',
"tests/orbits.rs":"#[test]\nfn a_year_is_a_year() {\n    assert_eq!(orbit::EARTH.position(1.0), orbit::EARTH.position(0.0));\n}\n",
"tests/glow.rs":"// The sun is bright. Do not look directly at this test.\n",
"examples/eclipse.rs":"//! Two discs, one line.\nfn main() {}\n",
"examples/saturn.rs":"//! Rings and all.\nfn main() {}\n",
"docs/glossary.md":"# Glossary\n\n**Perihelion**: the close bit.\n**Aphelion**: the other bit.\n",
"docs/kepler.md":"# Three laws\n\n1. Ellipses.\n2. Equal areas, equal times.\n3. `period² = radius³`\n",
"NOTES.md":"# Launch checklist\n\n- [x] Sun\n- [x] Planets\n- [ ] Demote Pluto, again\n",
}
COMMITS=["Let there be light","Add the inner planets","Give Saturn its rings","Teach Mercury to hurry","Fit the sky to any window",
 "Draw comet tails","Fix Uranus rolling the wrong way","Add a glow to the sun","Label the planets","Write the field guide"]
import re
RENAMED=re.sub(r"\bp\b","planet",FILES["src/sky.rs"])
