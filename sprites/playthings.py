"""The art for Clawd's garden, toys and visitors, on the same cell grid as
sprites/clawd.json: strings of palette keys, "." transparent. Flat colours, no
outlines except where something small needs one, light from the upper right."""

# one flower per slot: 7 wide, 12 tall, standing on the soil. P/p petals (light,
# shade), C the middle: coloured per flower from FLOWERS. G/g/L stem and leaves.
GREEN = {"G": "#4f9d5b", "g": "#3c7a46", "L": "#7cc47a", "s": "#d9b27c", "m": "#6b4a3a"}
STAGES = [
    [  # seed
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        "...s...",
        "..mmm..",
    ],
    [  # sprout
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".LL.LL.",
        "..LGL..",
        "...G...",
        "...G...",
        "...G...",
    ],
    [  # bud
        ".......",
        ".......",
        "...P...",
        "..pPP..",
        "..gPg..",
        "...G...",
        "...G...",
        ".LLG...",
        "..gG...",
        "...GLL.",
        "...Gg..",
        "...G...",
    ],
    [  # bloom
        "..PPP..",
        ".PPPPP.",
        "pPPCPPP",
        "ppCCCPP",
        ".ppCPP.",
        "..ppP..",
        "...G...",
        ".LLG...",
        "..gG.LL",
        "...GLg.",
        "...G...",
        "...G...",
    ],
]
DROOPING = [
    STAGES[0],
    [
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        "...G...",
        ".LLGLL.",
        "L..G..L",
        "...G...",
    ],
    [
        ".......",
        ".......",
        ".......",
        ".......",
        "...GG..",
        "..G..g.",
        "..G.pP.",
        "..G.PP.",
        "..G..p.",
        "gLG....",
        ".gGLg..",
        "..G....",
    ],
    [
        ".......",
        ".......",
        ".......",
        "...GG..",
        "..Ggg..",
        "..G.PP.",
        "..GPPPP",
        "..GpCCP",
        "..GppPp",
        "gLG.pp.",
        ".gGLg..",
        "..G....",
    ],
]
FLOWERS = {
    "pink": {"P": "#f272b6", "p": "#c94a92", "C": "#ffd35c"},
    "purple": {"P": "#a56bf0", "p": "#7645bd", "C": "#ffd35c"},
    "red": {"P": "#e8545a", "p": "#b3343f", "C": "#ffd35c"},
    "yellow": {"P": "#ffd84a", "p": "#d9a722", "C": "#8a4b22"},
    "white": {"P": "#faf9f5", "p": "#c9c7bd", "C": "#ffd35c"},
    "blue": {"P": "#55b7f5", "p": "#2f84c4", "C": "#faf9f5"},
    "gold": {"P": "#ffc83d", "p": "#d98e0b", "C": "#fff6c9"},
    # (its petals take a colour per row, below)
    "rainbow": {"P": "#e8545a", "p": "#a56bf0", "C": "#faf9f5"},
}
RAINBOW_ROWS = ["#e8545a", "#ff9a3d", "#ffd84a", "#5fc46a", "#55b7f5", "#a56bf0"]

PLANTER = {
    "palette": {
        "W": "#a86b45",
        "w": "#7a4a30",
        "h": "#c98a5c",
        "S": "#4a3128",
        "H": "#ec5fb0",
    },
    "rows": [
        ".SSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",
        "hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh",
        "wWWWWWWWWwWWWWWWWWWHWHWWWWWWWWWwWWWWWWWWw",
        "wWWWWWWWWwWWWWWWWWHHHHHWWWWWWWWwWWWWWWWWw",
        "wWWWWWWWWwWWWWWWWWWHHHWWWWWWWWWwWWWWWWWWw",
        "wWWWWWWWWwWWWWWWWWWWHWWWWWWWWWWwWWWWWWWWw",
        "wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww",
        "..www...............................www..",
    ],
}
WEED = {"palette": {"v": "#7d8f2a"}, "rows": [".v.v.", "v.v.v", ".vvv.", "..v.."]}

CAN = {
    "palette": {"P": "#8b4fe0", "p": "#6a37b8", "K": "#ec5fb0"},
    "rows": [
        "..ppp.....",
        ".p...p....",
        "PPPPPPP..p",
        "PKKKKKPPp.",
        "PPPPPPPP..",
        "PPPPPPP...",
        "ppppppp...",
    ],
}
BALL = {
    "palette": {"o": "#3a1f5c", "P": "#8b4fe0", "K": "#ec5fb0", "W": "#faf9f5"},
    "rows": [
        "..oooo..",
        ".oKKPPo.",
        "oKKKPPPo",
        "oKKWWPPo",
        "oPPWWKKo",
        "oPPPKKKo",
        ".oPPKKo.",
        "..oooo..",
    ],
}
COOKIE = {
    "palette": {"d": "#a86a30", "C": "#d9a15b", "D": "#4a2b1a"},
    "frames": [
        [
            "..dddd..",
            ".dCDCCd.",
            "dCCCCDCd",
            "dCDCCCCd",
            "dCCCDCCd",
            ".dCCCCd.",
            "..dddd..",
        ],
        [
            "..ddd...",
            ".dCDCd..",
            "dCCCCd..",
            "dCDCCCd.",
            "dCCCDCCd",
            ".dCCCCd.",
            "..dddd..",
        ],
        [
            "........",
            "........",
            "dC......",
            "dCDCd...",
            "dCCCDC..",
            ".dCCCCd.",
            "..dddd..",
        ],
    ],
}
BUTTERFLY = {
    "palette": {"A": "#ec5fb0", "B": "#8b4fe0", "k": "#141413"},
    "frames": [
        ["AA...AA", "AAAkAAA", ".BBkBB.", "..BkB..", "......."],
        ["..A.A..", "..AkA..", "..BkB..", "...k...", "......."],
    ],
}
BEE = {
    "palette": {"w": "#cfe8fa", "Y": "#ffd84a", "k": "#141413"},
    "frames": [
        ["..ww...", "..wwk..", ".YkYkkk", ".YkYkk.", "......."],
        [".......", ".www.k.", ".YkYkkk", ".YkYkk.", "......."],
    ],
}
SNAIL = {
    "palette": {"B": "#a0683a", "b": "#d99a5c", "e": "#a9c27a", "k": "#141413"},
    "frames": [
        [
            "..........",
            "...BBBB..k",
            "..BbbbbB.e",
            ".BbBBBbBee",
            ".BbBbBbBee",
            "eeBBBBBeee",
        ],
        [
            "..........",
            "...BBBB.k.",
            "..BbbbbBe.",
            ".BbBBBbBee",
            ".BbBbBbBee",
            ".eeBBBBeee",
        ],
    ],
}
CLOUD = {
    "palette": {"c": "#aebfd2", "s": "#7d93ab", "h": "#d3deea"},
    "rows": [
        "..............hhhhhhh.....................",
        "...........hhccccccccch....hhhhh..........",
        ".......hhhccccccccccccccchhcccccchh.......",
        "....hhcccccccccccccccccccccccccccccch.....",
        "..hcccccccccccccccccccccccccccccccccccch..",
        ".cccccccccccccccccccccccccccccccccccccccc.",
        ".sccccccccccccccccccccccccccccccccccccccs.",
        "...sssssssssssssssssssssssssssssssssss....",
    ],
}
DROP = "#55b7f5"

# his band: a guitar held across him, a drum kit in front, a microphone on a stand
GUITAR = {
    "palette": {"o": "#6a37b8", "O": "#a56bf0", "k": "#2a2433", "n": "#7a4a30", "h": "#c98a5c"},
    "rows": [
        "..............hh",
        ".............nhh",
        "............nn..",
        "....oo.....nn...",
        "..ooOOo...nn....",
        ".oOOOOOoonn.....",
        "oOOkkkOOnn......",
        "oOOkkkOOOo......",
        "oOOOOOOOo.......",
        ".ooOOooo........",
        "...oo...........",
    ],
}
DRUMS = {
    "palette": {"y": "#ffc83d", "k": "#6b6472", "w": "#faf9f5", "r": "#c94a92", "R": "#ec5fb0", "K": "#8b4fe0"},
    "rows": [
        "yyyyyy..................yyyyyy",
        "..k........................k..",
        "..k.......wwwwwwwwww.......k..",
        "..k......rrrrrrrrrrrr......k..",
        "..k......rRRRRRRRRRRr......k..",
        "..k......rRRwwwwwwRRr......k..",
        "..k......rRRwKKKKwRRr......k..",
        "..k......rRRwwwwwwRRr......k..",
        "..k......rRRRRRRRRRRr......k..",
        ".kkk......rrrrrrrrrr......kkk.",
    ],
}
STICK = {"palette": {"n": "#c98a5c", "w": "#faf9f5"}, "rows": ["w....", ".n...", "..n..", "...n.", "....n"]}
MIC = {
    "palette": {"k": "#2a2433", "g": "#b9b5c4", "m": "#6b6472"},
    "rows": [".ggg.", "ggkgg", "gkggg", ".ggg.", "..m..", "..m..", "..m..", "..m..", "..m..", "..m..", "..m..", ".mmm.", "mmmmm"],
}
# the disco: a mirror ball on its cord (two frames, so it glitters)
DISCO = {
    "palette": {"k": "#6b6472", "a": "#b9b5c4", "b": "#8f89a0", "w": "#ffffff", "p": "#ec5fb0", "u": "#8b4fe0"},
    "frames": [
        [
            "......k......", "......k......", "......k......", "......k......",
            "....aabaa....", "..abwabaabb..", ".aabbaapbbaa.", ".bbaawbbaabb.",
            "aabbaabbawbba", ".bbuabbaabba.", ".aabbaabbaab.", "..bbaabwaab..", "....abbaa....",
        ],
        [
            "......k......", "......k......", "......k......", "......k......",
            "....baaba....", "..baabwbbaa..", ".bbaawbbaabb.", ".aapbaabbwaa.",
            "bbaabbaabaabb", ".aabbawbbuab.", ".bbaabbaabba.", "..aawbaabba..", "....baabb....",
        ],
    ],
}
LIGHTS = ["#ec5fb0", "#8b4fe0", "#55b7f5", "#ffd84a", "#5fc46a"]
# worn on his head: a band over the top, a cup each side (20 wide: his head is 16)
HEADPHONES = {
    "palette": {"k": "#2a2433", "P": "#8b4fe0", "K": "#ec5fb0"},
    "rows": [
        "....kkkkkkkkkkkk....",
        "..kkk..........kkk..",
        ".kk..............kk.",
        ".k................k.",
        "PPk..............kPP",
        "PKP..............PKP",
        "PKP..............PKP",
        "PPP..............PPP",
    ],
}
WORN_FLOWER = [".PP.", "PCCP", ".PP."]

CATCH = {
    "fish": {
        "palette": {"B": "#5fb4e0", "b": "#3b86b0", "k": "#141413"},
        "rows": [
            "...BBB....",
            ".BBBBBB..b",
            "BkBBBBBBbb",
            "BBBBBBBBbb",
            ".bbbbbb..b",
            "...bbb....",
        ],
    },
    "boot": {
        "palette": {"d": "#4a3128", "D": "#7a4a30"},
        "rows": [
            "..ddd....",
            "..dDd....",
            "..dDd....",
            "..dDd....",
            "..dDddd..",
            "..dDDDDd.",
            "..ddddddd",
        ],
    },
    "seed": {
        "palette": {"k": "#7a4a30", "P": "#e0c08a", "Y": "#ffc83d"},
        "rows": [".kkkk.", ".PPPP.", "PPYYPP", "PYYYYP", "PPYYPP", "PPPPPP"],
    },
}
# particles
GLYPHS = {
    "note": (["..##", "..#.", "###.", "###."], "#8b4fe0"),
    "note_pink": ([".###", ".#.#", "##.#", "##.."], "#ec5fb0"),
    "pebble": (["##.", "###"], "#8d8a82"),
    "crumb": (["#"], "#a86a30"),
    "leaf": (["#.", ".#"], "#7d8f2a"),
}
