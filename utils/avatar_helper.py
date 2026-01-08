from flask import url_for

def avatar_url(entity_type, entity_id):
    """Gera URL para avatar de usuário ou restaurante"""
    if entity_type == 'user':
        return url_for('user_avatar', user_id=entity_id)
    elif entity_type == 'restaurant':
        return url_for('restaurant_avatar', restaurant_id=entity_id)
    return None

def avatar_img_tag(entity_type, entity_id, name, css_class="w-10 h-10 rounded-full"):
    """Gera tag img para avatar com fallback"""
    avatar_url_path = avatar_url(entity_type, entity_id)
    if avatar_url_path:
        return f'<img src="{avatar_url_path}" alt="{name}" class="{css_class}" onerror="this.style.display=\'none\'">'
    return f'<div class="{css_class} bg-blue-500 flex items-center justify-center text-white font-bold">{name[0].upper()}</div>'