# every command line of an agent begins with this (BASH_ENV, engine/hangs.py): a program that asks for input finds an end instead of waiting for ever
[ -r "$APP_NOTHING" ] && exec < "$APP_NOTHING"
