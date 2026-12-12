from django import forms


class DataAttrsSelect(forms.Select):
    """Select that adds data-* attributes to each <option>.

    ``data_attrs`` maps the attribute name to a callable that receives the
    model instance, e.g. ``{'stock': lambda p: p.quantity}``.
    """

    def __init__(self, *args, data_attrs=None, **kwargs):
        self.data_attrs = data_attrs or {}
        super().__init__(*args, **kwargs)

    def create_option(self, name, value, *args, **kwargs):
        option = super().create_option(name, value, *args, **kwargs)
        instance = getattr(value, 'instance', None)
        if instance is not None:
            for attr, getter in self.data_attrs.items():
                option['attrs'][f'data-{attr}'] = getter(instance)
        return option
