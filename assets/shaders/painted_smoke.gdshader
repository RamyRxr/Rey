shader_type canvas_item;
// Painted chimney smoke: waves climb it, wider the higher they get, and it thins and thickens.

uniform vec2 strip_origin = vec2(0.0);  // Where this image's corner is, in the layer's pixels.
uniform float top = 0.0;                // The top of the smoke and the chimney, in the layer's pixels.
uniform float bottom = 100.0;
uniform float drift_px = 13.0;
uniform float strength = 1.0;           // 0 shows the painting exactly as it was painted.
const float LOOP_SECONDS = 12.0;

varying vec2 layer_position;
varying vec4 vertex_color;

void vertex() {
	vertex_color = COLOR;
	layer_position = VERTEX + strip_origin;
}

void fragment() {
	float turn = TAU * TIME / LOOP_SECONDS;
	float height = clamp((bottom - layer_position.y) / (bottom - top), 0.0, 1.0);
	vec2 offset = vec2(sin(turn * 3.0 - height * 7.0) + 0.35 * sin(turn * 7.0 - height * 17.0),
			0.6 * sin(turn * 4.0 - height * 9.0)) * drift_px * height;
	vec4 color = texture(TEXTURE, UV - offset * strength * TEXTURE_PIXEL_SIZE);
	float thickness = 0.86 + 0.14 * sin(turn * 5.0 - height * 11.0);
	color.a *= mix(1.0, thickness, strength);
	COLOR = color * vertex_color;
}
