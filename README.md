# MeshCheck

Read-only topology checks for Blender scenes. Get object names and zero-based
mesh element IDs in JSON for review in Blender or automated build checks.
Tested on Blender 5.2.3 LTS. No add-on installation or pip packages required.

## Quick start

Download the source and run from its folder with Blender on PATH.
Use an unused report filename. Existing files are never overwritten.

    blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P test_meshcheck.py
    blender -b --factory-startup --disable-autoexec model.blend --python-exit-code 1 -P meshcheck.py -- --out review.json

Add --strict after the output filename to fail on any finding, after writing
the report. Use --python-exit-code 1 as shown so Blender propagates errors.
For a one-command demo with a deliberately open triangle, run:

    blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P demo.py -- --out triangle.json

## Reading a report

    {"schema":1,"objects":[{"object":"Triangle","issues":{"boundary_edges":[0,1,2]}}],"findings":3}

| JSON key | Values |
| --- | --- |
| boundary_edges | edges with one incident face |
| wire_edges | edges with no faces |
| overused_edges | edges shared by more than two faces |
| winding_conflicts | two adjacent faces traverse the edge in the same direction |
| isolated_vertices | vertices with no edges |
| coincident_vertices | first and subsequent vertex IDs at exactly equal local coordinates |
| duplicate_faces | pairs of face IDs sharing the same edge set |
| zero_area_faces | faces with zero Blender area |

Only nonempty categories appear. Counts include overlapping findings.
Open surfaces and seams can be intentional. An empty list of issues does
not establish watertightness, outward normals or physical support.

The checker reads all mesh objects in the active scene, including hidden
objects, using original mesh data before modifiers and object transforms.
Shared data is reported once per object. Exit Edit Mode first. A scene without meshes or a mesh with no vertices raises an error. No intersection tests, repairs or network requests.
Use trusted files and scripts. Reports include object names.

## 한국어 안내

Blender 원본 메시를 검사해 오브젝트 이름과 문제 요소 번호를 JSON으로 저장합니다.
위 명령에서 model.blend를 모델 경로로 바꾸세요. 기존 보고서는 덮어쓰지 않습니다.
의도적으로 열린 면도 경계선으로 표시됩니다. 결과를 확인한 후 수정 여부를 결정하세요.
관통 검사와 자동 수정은 지원하지 않습니다.

## Contributing

For a reproducible issue, include Blender version, expected IDs and a
minimal synthetic example. Keep private production scenes out of reports.
Run test_meshcheck.py in the factory scene before proposing changes.
