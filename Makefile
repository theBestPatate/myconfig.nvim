# Install this Neovim config to $(NVIM_DIR), backing up whatever is deployed.
#
#   make install   back up the deployed config, then replace it with this repo
#   make backup    back up the deployed config only
#
# Backups are full directory copies under ~/.local/share/nvim/backups/.
# Cloning the repo straight into ~/.config/nvim and running make install is a
# no-op: the repo already is the deployed config.

NVIM_DIR   ?= $(HOME)/.config/nvim
BACKUP_DIR ?= $(HOME)/.local/share/nvim/backups
REPO       := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
DEST       := $(abspath $(NVIM_DIR))
BACKUP     := $(BACKUP_DIR)/nvim.$(shell date +%Y%m%d-%H%M%S).bak

.PHONY: install backup

install: backup
	@if [ "$(DEST)" = "/" ] || [ "$(DEST)" = "$(HOME)" ]; then \
		echo "refusing to install over $(DEST)"; exit 1; \
	fi
	@if [ "$(REPO)" != "$(DEST)" ]; then \
		rm -rf "$(DEST)"; \
		mkdir -p "$(DEST)"; \
		tar -C "$(REPO)" --exclude=./.git -cf - . | tar -C "$(DEST)" -xf -; \
		echo "Installed this config at $(DEST)"; \
	else \
		echo "$(DEST) is already this repo, nothing to copy"; \
	fi
	@echo "Start nvim to install plugins."

backup:
	@if [ -d "$(DEST)" ] && [ "$(REPO)" != "$(DEST)" ] && ! diff -rq --exclude=.git "$(REPO)" "$(DEST)" >/dev/null 2>&1; then \
		mkdir -p "$(BACKUP_DIR)"; \
		b="$(BACKUP)"; \
		[ -e "$$b" ] && b="$$b-$$$$"; \
		cp -a "$(DEST)" "$$b"; \
		echo "Backed up existing config to $$b"; \
	else \
		echo "No existing config to back up"; \
	fi
