//! Command-line entry: parse arguments, do the work through the library, print the result.
//! Errors carry context and exit non-zero with a readable message.

use std::io::{self, Write};
use std::path::PathBuf;

use anyhow::Context;
use clap::Parser;

/// Count lines, words and bytes in a file.
#[derive(Parser)]
#[command(version, about)]
struct Cli {
    /// File to read
    path: PathBuf,
}

fn main() -> anyhow::Result<()> {
    let cli = Cli::parse();
    let text = std::fs::read_to_string(&cli.path).with_context(|| format!("reading {}", cli.path.display()))?;
    let counts = __PKG__::count(&text);
    let mut out = io::stdout().lock();
    writeln!(out, "{} {} {} {}", counts.lines, counts.words, counts.bytes, cli.path.display())?;
    Ok(())
}
