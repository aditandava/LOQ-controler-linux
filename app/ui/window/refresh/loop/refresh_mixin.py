class RefreshMixin(RefreshSpinMixin, RefreshRunMixin, RefreshShowMixin):
    """Periodic refresh. show_data() hands the new data to the show_* mixins."""
