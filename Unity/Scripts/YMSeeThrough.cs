using UnityEngine;
using UnityEngine.Rendering;

/// Put this on the character. Map surfaces between a camera and the character turn into dots (MapSee in MapPasses.hlsl).
/// The hole is small in the open and widens when a collider (building, bridge) really stands in the way, so the road shows too.
/// shortcut: one character and one game camera at a time. Use an array of centers when several must show.
[ExecuteAlways]
public class YMSeeThrough : MonoBehaviour
{
    static readonly int See = Shader.PropertyToID("_YMSee"), Shape = Shader.PropertyToID("_YMSeeShape");
    [Tooltip("Character height in meters, after scale")] public float height = 3.6f;
    [Tooltip("Hole radius in meters in the open: trees and props")] public float radius = 4.5f;
    [Min(.01f)] public float softEdge = 2.2f;
    [Tooltip("Hole radius in meters behind a building or under a bridge")] public float hiddenRadius = 10;
    [Min(.01f)] public float hiddenSoftEdge = 4;
    [Min(.01f), Tooltip("Seconds from one size to the other")] public float openTime = .3f;
    [Range(0, 1), Tooltip("Share of the wall removed in the middle")] public float strength = 1;
    float open;

    void OnEnable() => RenderPipelineManager.beginCameraRendering += Begin;

    void OnDisable()
    {
        RenderPipelineManager.beginCameraRendering -= Begin;
        Shader.SetGlobalVector(See, Vector4.zero);
    }

    void Begin(ScriptableRenderContext context, Camera cam)
    {
        var feet = transform.position;
        var chest = feet + Vector3.up * (height * .5f);
        // Asset previews share these globals but not this place.
        bool on = cam.cameraType == CameraType.Game || cam.cameraType == CameraType.SceneView;
        if (cam.cameraType == CameraType.Game)
        {
            // Stops above the head, over the invisible 3 m forest walls. From the camera inward, because mesh colliders are hit from outside only.
            var eye = cam.transform.position;
            var end = chest + (eye - chest).normalized * (height * .75f);
            float goal = Physics.Linecast(eye, end, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) ? 1 : 0;
            open = Application.isPlaying ? Mathf.MoveTowards(open, goal, Time.deltaTime / openTime) : goal;
        }
        Shader.SetGlobalVector(See, new Vector4(chest.x, chest.y, chest.z, on ? Mathf.Lerp(radius, hiddenRadius, open) : 0));
        Shader.SetGlobalVector(Shape, new Vector4(feet.y, Mathf.Lerp(softEdge, hiddenSoftEdge, open), strength, 0));
    }
}
