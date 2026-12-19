"""Shared print palette. Use markers as well as color."""
INK = '#182E52'
OBSERVED = '#147977'
CONTRAST = '#B4542C'
LABEL = '#354962'
GRID = '#D7E0E4'
FONT = 'Times New Roman'
def matplotlib_style():
    return {'font.family':FONT, 'font.size':12, 'text.color':INK,
            'axes.labelcolor':INK, 'axes.edgecolor':LABEL, 'grid.color':GRID,
            'axes.spines.top':False, 'axes.spines.right':False,
            'figure.facecolor':'white', 'savefig.dpi':300, 'pdf.fonttype':42}
