var plasma = getApiVersion(1);
var layout = {
    "desktops": [
        {
            "applets": [],
            "config": {
                "/Wallpaper/a2n.blur/General": {
                    "BlurRadius": "20",
                    "ActiveColorColor": "#51a2da"
                }
            },
            "wallpaperPlugin": "a2n.blur"
        }
    ],
    "panels": [
        {
            "alignment": "center",
            "applets": [
                {
                    "config": {
                        "/": {
                            "popupHeight": "375",
                            "popupWidth": "525"
                        },
                        "/ConfigDialog": {
                            "DialogHeight": "630",
                            "DialogWidth": "810"
                        }
                    },
                    "plugin": "org.kde.plasma.appmenu"
                },
                {
                    "config": {
                        "/General": {
                            "length": "500"
                        }
                    },
                    "plugin": "org.kde.plasma.panelspacer"
                },
                {
                    "config": {
                        "/": {
                            "popupHeight": "451",
                            "popupWidth": "810"
                        },
                        "/Appearance": {
                            "dateDisplayFormat": "BelowTime",
                            "displayTimezoneFormat": "FullText",
                            "enabledCalendarPlugins": "pimevents",
                            "firstDayOfWeek": "1",
                            "fontFamily": "Inter",
                            "fontWeight": "400",
                            "showSeconds": "Always",
                            "showWeekNumbers": "true",
                            "use24hFormat": "2"
                        },
                        "/ConfigDialog": {
                            "DialogHeight": "630",
                            "DialogWidth": "810"
                        }
                    },
                    "plugin": "org.kde.plasma.digitalclock"
                },
                {
                    "config": {
                        "/General": {
                            "expanding": "false",
                            "length": "612"
                        }
                    },
                    "plugin": "org.kde.plasma.panelspacer"
                },
                {
                    "config": {},
                    "plugin": "org.kde.plasma.systemtray"
                },
                {
                    "config": {
                        "/General": {
                            "expanding": "false",
                            "length": "30"
                        }
                    },
                    "plugin": "org.kde.plasma.panelspacer"
                },
                {
                    "config": {},
                    "plugin": "org.kde.plasma.minimizeall"
                },
                {
                    "config": {
                        "/": {
                            "popupHeight": "375",
                            "popupWidth": "525"
                        }
                    },
                    "plugin": "org.kde.kdeconnect"
                },
                {
                    "config": {
                        "/": {
                            "popupHeight": "433",
                            "popupWidth": "324"
                        }
                    },
                    "plugin": "org.kde.plasma.notifications"
                },
                {
                    "config": {
                        "/": {
                            "popupHeight": "32",
                            "popupWidth": "630"
                        }
                    },
                    "plugin": "org.kde.milou"
                }
            ],
            "config": {
                "/": {
                    "formfactor": "2",
                    "immutability": "1",
                    "lastScreen": "0",
                    "wallpaperplugin": "org.kde.image"
                }
            },
            "height": 2.125,
            "hiding": "normal",
            "location": "top",
            "maximumLength": 128,
            "minimumLength": 128,
            "offset": 0
        },
        {
            "alignment": "center",
            "applets": [
                {
                    "config": {
                        "/ConfigDialog": {
                            "DialogHeight": "630",
                            "DialogWidth": "810"
                        },
                        "/General": {
                            "alphaSort": "true",
                            "customButtonImage": "start-here",
                            "favoritesPortedToKAstats": "true",
                            "recentOrdering": "1",
                            "useCustomButtonImage": "true"
                        }
                    },
                    "plugin": "org.kde.plasma.kickerdash"
                },
                {
                    "config": {
                        "/ConfigDialog": {
                            "DialogHeight": "630",
                            "DialogWidth": "810"
                        },
                        "/General": {
                            "showWindowIcons": "true",
                            "wrapPage": "true"
                        }
                    },
                    "plugin": "org.kde.plasma.pager"
                },
                {
                    "config": {
                        "/ConfigDialog": {
                            "DialogHeight": "630",
                            "DialogWidth": "810"
                        },
                        "/General": {
                            "launchers": "applications:com.brave.Browser.desktop,applications:org.telegram.desktop.desktop,applications:t3-code-nightly.desktop,applications:chatgpt.desktop,applications:dev.zed.Zed.desktop,applications:tabby.desktop",
                            "showOnlyCurrentScreen": "true"
                        }
                    },
                    "plugin": "org.kde.plasma.icontasks"
                },
                {
                    "config": {
                        "/": {
                            "formfactor": "0",
                            "immutability": "1",
                            "lastScreen": "-1",
                            "popupHeight": "266",
                            "popupWidth": "360",
                            "wallpaperplugin": ""
                        },
                        "/ConfigDialog": {
                            "DialogHeight": "615",
                            "DialogWidth": "810"
                        },
                        "/General": {
                            "icon": "folder-download",
                            "sortDesc": "true",
                            "sortMode": "2",
                            "toolTips": "true",
                            "useCustomIcon": "true",
                            "viewMode": "1"
                        }
                    },
                    "plugin": "org.kde.plasma.folder"
                }
            ],
            "config": {
                "/": {
                    "formfactor": "2",
                    "immutability": "1",
                    "lastScreen": "0",
                    "wallpaperplugin": "org.kde.image"
                }
            },
            "height": 3.75,
            "hiding": "dodgewindows",
            "location": "bottom",
            "maximumLength": 99.5,
            "minimumLength": 28.8125,
            "offset": 0
        }
    ],
    "serializationFormatVersion": "1"
};
layout.panels[1].applets[3].config["/General"].url = "file://" + userDataPath("downloads");
plasma.loadSerializedLayout(layout);
