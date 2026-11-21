shader_type canvas_item;
// Plants that move: grass and reeds sway from their base, fronds swing from their top, and leaf
// crowns rustle. Rey pushes them aside as he walks through (player_position is his feet, set by
// the player every frame). The sprite's origin is the plant's anchor: its base, or its top when
// hanging.

global uniform vec2 player_position;

uniform float sway_px = 5.0;      // How far the moving end travels in the wind, in pixels.
uniform float speed = 1.3;        // How fast the wind sways it.
uniform float gust = 0.6;         // Slow gusts on top of the sway.
uniform bool hanging = false;     // Anchored at the top (fronds) instead of the bottom.
uniform float push_px = 18.0;     // How far Rey pushes the moving end aside.
uniform float push_reach = 72.0;  // How close Rey must be (sideways, in pixels) to push it.
uniform float rustle_px = 0.0;    // Leaves: a small shimmer over the whole sprite, in pixels.

// The vertex colour (modulate). In fragment(), COLOR already holds texture x vertex colour, so a
// shifted texture lookup must multiply by this, not by COLOR again.
varying vec4 vertex_color;

void vertex() {
	vertex_color = COLOR;
	vec2 anchor = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xy;
	// A sprite is one quad: its far end (weight 1) moves and its anchored end (weight 0) stays put.
	float weight = hanging ? UV.y : 1.0 - UV.y;
	float phase = anchor.x * 0.013;
	float wind = sin(TIME * speed + phase) * 0.7 + sin(TIME * speed * 0.37 + phase * 0.5) * gust;
	vec2 offset = player_position - anchor;
	float beside = 1.0 - smoothstep(0.0, push_reach, abs(offset.x));
	float level = hanging
		? step(anchor.y - 20.0, player_position.y) * step(player_position.y - 150.0, anchor.y + 220.0)
		: 1.0 - smoothstep(60.0, 140.0, abs(offset.y));
	float shove = -sign(offset.x) * beside * level * push_px;
	float scale_x = MODEL_MATRIX[0].x;
	if (abs(scale_x) > 0.001) {
		VERTEX.x += (wind * sway_px + shove) * weight / scale_x;
	}
}

void fragment() {
	if (rustle_px > 0.0) {
		vec2 shimmer = vec2(sin(TIME * 1.7 + UV.y * 41.0 + UV.x * 7.0), cos(TIME * 1.3 + UV.x * 37.0));
		COLOR = texture(TEXTURE, UV + shimmer * rustle_px * TEXTURE_PIXEL_SIZE) * vertex_color;
	}
}
