shader_type canvas_item;
#include "res://assets/shaders/room_band.gdshaderinc"
// A painted waterfall: its strokes slide down and start over, as two copies that fade into each
// other so the restart never shows. The waterfall's own shape (its alpha) stays where it is.

uniform vec2 strip_origin = vec2(0.0);  // Where this image's corner is, in the layer's pixels.
uniform float top = 0.0;                // The top and the foot of the fall, in the layer's pixels.
uniform float bottom = 100.0;
uniform float slide_px = 46.0;          // How far the strokes slide before they start over.
uniform float strength = 1.0;           // 0 shows the painting exactly as it was painted.
const float SLIDE_SECONDS = 1.5;        // Divides the 12-second loop.

varying vec4 vertex_color;
varying float world_x;

void vertex() {
	vertex_color = COLOR;
	world_x = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).x;
}

// Where a copy's strokes come from (how far up or down, in pixels), at its phase of the slide.
float slide(float y, float phase) {
	return (clamp(y - (phase - 0.5) * slide_px, top, bottom) - y) * strength;
}

void fragment() {
	vec2 layer_position = strip_origin + UV / TEXTURE_PIXEL_SIZE;   // From its texture: copies match.
	vec4 here = texture(TEXTURE, UV);
	float phase = fract(TIME / SLIDE_SECONDS);
	float other = fract(phase + 0.5);
	vec4 first = texture(TEXTURE, UV + vec2(0.0, slide(layer_position.y, phase) * TEXTURE_PIXEL_SIZE.y));
	vec4 second = texture(TEXTURE, UV + vec2(0.0, slide(layer_position.y, other) * TEXTURE_PIXEL_SIZE.y));
	first.rgb = mix(here.rgb, first.rgb, smoothstep(0.0, 0.5, first.a));
	second.rgb = mix(here.rgb, second.rgb, smoothstep(0.0, 0.5, second.a));
	COLOR = vec4(mix(first.rgb, second.rgb, abs(phase * 2.0 - 1.0)), here.a) * vertex_color;
	COLOR.a *= room_band(world_x);
}
