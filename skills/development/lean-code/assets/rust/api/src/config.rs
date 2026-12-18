//! Settings from the environment, parsed once at startup: a bad value stops the process at boot,
//! not on first use. Read `std::env` nowhere else.

use std::{env, str::FromStr};

#[derive(Debug, Clone)]
pub struct Config {
    pub port: u16,
    pub log_json: bool,
}

#[derive(Debug, thiserror::Error)]
#[error("environment variable {name} has an invalid value: {value:?}")]
pub struct ConfigError {
    name: &'static str,
    value: String,
}

impl Config {
    pub fn from_env() -> Result<Self, ConfigError> {
        Ok(Self {
            port: parse_or("PORT", 8000)?,
            log_json: parse_or("LOG_JSON", false)?,
        })
    }
}

/// The variable parsed as `T`, or `default` when it is unset. For a required value, return an
/// error when it is unset instead of a default.
fn parse_or<T: FromStr>(name: &'static str, default: T) -> Result<T, ConfigError> {
    let Ok(value) = env::var(name) else {
        return Ok(default);
    };
    value.parse().map_err(|_| ConfigError { name, value })
}
