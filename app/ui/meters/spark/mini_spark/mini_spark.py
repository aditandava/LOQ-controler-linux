class MiniSpark(MiniSparkSetupMixin, MiniSparkMathMixin, MiniSparkPaintMixin):
    """A thin live graph: the line slides along as every new reading arrives, its end eases to
    the new value and a soft dot pulses on it. A small arrow says whether the reading is
    going up or down. Still (but correct) when GTK animations are switched off."""
