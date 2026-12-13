import unreal
out = open("C:/Users/rishi/Downloads/AAACutscene/pom_test_out.txt", "w")
try:
    fn = unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/ParallaxOcclusionMapping.ParallaxOcclusionMapping")
    out.write(f"fn: {fn}\n")
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_POM_Test", "/Game/GeneratedCutscenes", unreal.Material, unreal.MaterialFactoryNew())
    call = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionMaterialFunctionCall, 0, 0)
    call.set_editor_property("material_function", fn)
    for i in call.get_editor_property("function_inputs"):
        out.write("IN: " + str(i.get_editor_property("input").get_editor_property("input_name")) + "\n")
    for o in call.get_editor_property("function_outputs"):
        out.write("OUT: " + str(o.get_editor_property("output").get_editor_property("output_name")) + "\n")
    unreal.EditorAssetLibrary.delete_asset("/Game/GeneratedCutscenes/M_POM_Test")
except Exception as e:
    out.write("ERR " + repr(e) + "\n")
out.write("done\n")
out.close()
