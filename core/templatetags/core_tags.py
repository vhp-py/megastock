from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

# Minimal inline icon set (24x24, stroke based) to avoid extra requests.
ICONS = {
    'dashboard': '<rect x="3" y="3" width="7" height="9" rx="1"/>'
                 '<rect x="14" y="3" width="7" height="5" rx="1"/>'
                 '<rect x="14" y="12" width="7" height="9" rx="1"/>'
                 '<rect x="3" y="16" width="7" height="5" rx="1"/>',
    'plus': '<path d="M12 5v14M5 12h14"/>',
    'history': '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>'
               '<path d="M12 7v5l3 2"/>',
    'box': '<path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="m3 8 9 5 9-5"/>'
           '<path d="M12 13v8"/>',
    'bell': '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/>'
            '<path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>',
    'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2'
           'm-7.07-17.07 1.41 1.41m11.32 11.32 1.41 1.41M2 12h2M20 12h2'
           'm-17.07 7.07 1.41-1.41m11.32-11.32 1.41-1.41"/>',
    'moon': '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    'logout': '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>'
              '<path d="m16 17 5-5-5-5"/><path d="M21 12H9"/>',
    'menu': '<path d="M4 6h16M4 12h16M4 18h16"/>',
    'close': '<path d="M18 6 6 18M6 6l12 12"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'calendar': '<rect x="3" y="4" width="18" height="17" rx="2"/>'
                '<path d="M16 2v4M8 2v4M3 10h18"/>',
    'alert': '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 '
             '1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4M12 17h.01"/>',
    'check': '<path d="M20 6 9 17l-5-5"/>',
    'x': '<path d="M18 6 6 18M6 6l12 12"/>',
    'download': '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>'
                '<path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',
    'search': '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    'edit': '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3'
            'L7 19l-4 1 1-4Z"/>',
    'trash': '<path d="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6"/>',
    'arrow-left': '<path d="M19 12H5M12 19l-7-7 7-7"/>',
    'eye': '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"/>'
           '<circle cx="12" cy="12" r="3"/>',
    'filter': '<path d="M22 3H2l8 9.46V19l4 2v-8.54Z"/>',
    'admin': '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
}


@register.simple_tag
def icon(name, size=20, css_class=''):
    paths = ICONS.get(name, '')
    return format_html(
        '<svg class="icon {}" width="{}" height="{}" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" '
        'focusable="false">{}</svg>',
        css_class,
        size,
        size,
        mark_safe(paths),
    )


@register.simple_tag(takes_context=True)
def nav_active(context, *view_names):
    """Return 'is-active' when the current URL matches a view name."""
    request = context.get('request')
    match = getattr(request, 'resolver_match', None)
    if match and match.view_name in view_names:
        return 'is-active'
    return ''


@register.filter
def status_class(status):
    return {
        'pending': 'warning',
        'approved': 'success',
        'rejected': 'danger',
    }.get(status, 'neutral')
