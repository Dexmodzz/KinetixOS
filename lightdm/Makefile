.PHONY: install print-config

LIGHTDM_DIR = $(DESTDIR)/etc/lightdm
LIGHTDM_CONF = $(LIGHTDM_DIR)/lightdm.conf
PIXMAPS_DIR = $(DESTDIR)/usr/share/pixmaps
THEME_DIR = $(DESTDIR)/usr/share/themes/KinetixOS-Login
LIGHTDM_SEAT_SECTION ?= Seat:*
LIGHTDM_GREETER_SESSION ?= slick-greeter
LIGHTDM_USER_SESSION ?= dwm
LIGHTDM_SESSION_WRAPPER ?=
LIGHTDM_LOGIND_CHECK ?= true
LIGHTDM_DISPLAY_SETUP ?= /usr/libexec/kinetixos/lightdm-display-setup

print-config:
	@if [ "$(LIGHTDM_LOGIND_CHECK)" = true ]; then \
		printf '%s\n' '[LightDM]'; \
		printf '%s\n' 'logind-check-graphical=true'; \
		printf '\n'; \
	fi; \
	printf '[%s]\n' "$(LIGHTDM_SEAT_SECTION)"; \
	printf 'greeter-session=%s\n' "$(LIGHTDM_GREETER_SESSION)"; \
	printf 'user-session=%s\n' "$(LIGHTDM_USER_SESSION)"; \
	printf 'display-setup-script=%s\n' "$(LIGHTDM_DISPLAY_SETUP)"; \
	if [ -n "$(LIGHTDM_SESSION_WRAPPER)" ]; then \
		printf 'session-wrapper=%s\n' "$(LIGHTDM_SESSION_WRAPPER)"; \
	fi

install:
	tmp=$$(mktemp); \
	trap 'rm -f "$$tmp"' EXIT; \
	$(MAKE) --no-print-directory print-config >"$$tmp"; \
	if [ -f $(LIGHTDM_CONF) ] && ! cmp -s "$$tmp" $(LIGHTDM_CONF); then \
		cp -a $(LIGHTDM_CONF) $(LIGHTDM_CONF).kinetixos.$$(date +%Y%m%d%H%M%S).bak; \
	fi; \
	install -Dm644 "$$tmp"                           $(LIGHTDM_CONF)
	install -Dm755 kinetixos-display-setup           $(DESTDIR)$(LIGHTDM_DISPLAY_SETUP)
	install -Dm644 slick-greeter.conf                $(LIGHTDM_DIR)/slick-greeter.conf
	install -Dm644 theme/gtk.css                     $(THEME_DIR)/gtk-3.0/gtk.css
	install -Dm644 wallpaper.jpg                     $(PIXMAPS_DIR)/kinetixos.jpg
	install -Dm644 ../branding/kinetixos-logo.png   $(PIXMAPS_DIR)/kinetixos-logo.png
