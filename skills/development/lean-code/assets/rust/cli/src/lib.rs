//! The tool's logic lives here as plain functions, so tests call it directly; `main.rs` only
//! parses arguments, reads input and prints. The example counts like `wc`: replace it.

/// Line, word and byte counts of a text.
#[derive(Debug, PartialEq, Eq)]
pub struct Counts {
    pub lines: usize,
    pub words: usize,
    pub bytes: usize,
}

pub fn count(text: &str) -> Counts {
    Counts {
        lines: text.lines().count(),
        words: text.split_whitespace().count(),
        bytes: text.len(),
    }
}

#[cfg(test)]
mod tests {
    use super::{Counts, count};

    #[test]
    fn counts_lines_words_and_bytes() {
        assert_eq!(count("one two\nthree\n"), Counts { lines: 2, words: 3, bytes: 14 });
    }

    #[test]
    fn empty_text_counts_zero() {
        assert_eq!(count(""), Counts { lines: 0, words: 0, bytes: 0 });
    }
}
