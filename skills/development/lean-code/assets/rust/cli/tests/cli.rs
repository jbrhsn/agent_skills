//! End-to-end tests of the built binary. Cargo sets `CARGO_BIN_EXE_<name>` for integration
//! tests, so no extra crate is needed to find and run it.

use std::process::Command;

const BIN: &str = env!("CARGO_BIN_EXE___NAME__");

#[test]
fn prints_counts_for_a_file() {
    let dir = std::env::temp_dir().join(format!("__PKG___{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let path = dir.join("input.txt");
    std::fs::write(&path, "one two\nthree\n").unwrap();

    let output = Command::new(BIN).arg(&path).output().unwrap();

    assert!(output.status.success());
    assert!(String::from_utf8(output.stdout).unwrap().starts_with("2 3 14 "));
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn missing_file_fails_with_a_message() {
    let output = Command::new(BIN).arg("does-not-exist.txt").output().unwrap();

    assert!(!output.status.success());
    assert!(String::from_utf8(output.stderr).unwrap().contains("reading does-not-exist.txt"));
}
