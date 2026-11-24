shader_type canvas_item;
// Painted water: its strokes slide and stretch sideways, small and slow at the far shore, wider
// near the front, and its highlights glint.

uniform vec2 strip_origin = vec2(0.0);  // Where this image's corner is, in the layer's pixels.
uniform float top = 0.0;                // The far shore and the near bank, in the layer's pixels.
uniform float bottom = 100.0;
uniform float ripple_px = 5.0;
uniform float glint = 0.5;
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
	float near = clamp((layer_position.y - top) / (bottom - top), 0.0, 1.0);
	float rows = sqrt(near) * 34.0;  // Ripples are packed closer together in the distance.
	float shift = sin(rows * 1.7 - turn * 7.0 + layer_position.x * 0.006) * 0.6
			+ sin(rows * 3.1 + turn * 5.0 - layer_position.x * 0.011) * 0.4;
	float rise = sin(turn * 4.0 + layer_position.x * 0.02 + rows) * 0.35;
	vec2 offset = vec2(shift, rise) * ripple_px * mix(0.15, 1.0, near) * smoothstep(0.0, 0.06, near);
	vec4 color = texture(TEXTURE, UV - offset * strength * TEXTURE_PIXEL_SIZE);
	float light = dot(color.rgb, vec3(0.2126, 0.7152, 0.0722));
	float sparkle = 0.5 + 0.5 * sin(turn * 6.0 + layer_position.x * 0.045 + rows * 5.0);
	color.rgb *= 1.0 + strength * glint * smoothstep(0.12, 0.4, light) * (sparkle * sparkle - 0.3);
	COLOR = color * vertex_color;
}
