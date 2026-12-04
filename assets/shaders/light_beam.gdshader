shader_type canvas_item;
render_mode blend_add;
#include "res://assets/shaders/room_band.gdshaderinc"
// A soft shaft of light: brightest down its middle, fading at its sides and both ends, and
// slowly breathing. UV.x runs across the shaft, UV.y along it.

uniform vec4 tint : source_color = vec4(1.0, 0.86, 0.6, 1.0);
uniform float energy = 0.1;
uniform float breathe = 0.3;  // How much the brightness swells and fades.
uniform float phase = 0.0;    // Offsets the breathing, so shafts don't pulse together.

varying float world_x;

void vertex() {
	world_x = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).x;
}

void fragment() {
	float across = 1.0 - smoothstep(0.05, 0.5, abs(UV.x - 0.5));
	float along = smoothstep(0.0, 0.25, UV.y) * (1.0 - smoothstep(0.45, 1.0, UV.y));
	float pulse = 1.0 + breathe * sin(TIME * 0.45 + phase);
	COLOR = vec4(tint.rgb, clamp(energy * pulse * across * along, 0.0, 1.0) * room_band(world_x));
}
