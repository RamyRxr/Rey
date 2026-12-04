shader_type canvas_item;
render_mode blend_add;
// A room's glow in a background layer (a lit window, a lamp), added as light, shown only within
// its band (room_band.gdshaderinc), like room_background.gdshader.
#include "res://assets/shaders/room_band.gdshaderinc"

varying float world_x;

void vertex() {
	world_x = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).x;
}

void fragment() {
	COLOR.a *= room_band(world_x);
}
