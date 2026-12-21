import unittest

from scripts.validate_pilot_render_contract import CHANNELS, validate


class PilotRenderContractTests(unittest.TestCase):
    def setUp(self):
        self.root = """import {Composition} from 'remotion';
import {EngineSmokeTest} from './EngineSmokeTest';
import {PaperBoatEpisode} from './PaperBoatEpisode';
import {MotionLayerRegression} from './MotionLayerRegression';
import {AtmosphereContinuityRegression} from './AtmosphereContinuityRegression';
export const Root = () => <>
<Composition id="EngineSmokeTest" component={EngineSmokeTest} />
<Composition id="MotionLayerRegression" component={MotionLayerRegression} />
<Composition id="AtmosphereContinuityRegression" component={AtmosphereContinuityRegression} />
<Composition id="PaperBoatDevelopmentPreview" component={PaperBoatEpisode} />
</>;"""
        self.episode = "const shotFrames = 5 * fps; const pilotDurationInFrames = 50 * 30; const source = staticFile(shotFiles[shotIndex]); return <Img src={source} />;"
        self.workflow = "npm run render:smoke\nvideo/out/engine-smoke-test.mp4"
        self.storyboards = {"pilots": [
            {"channel": c, "shots": [[f"{i:02d}", f"{(i-1)*5}-{i*5}", "visual", "purpose"] for i in range(1, 11)]}
            for c in sorted(CHANNELS)
        ]}

    def test_valid_smoke_only_contract_passes(self):
        self.assertEqual(validate(self.root, self.episode, self.storyboards, self.workflow), [])

    def test_production_registration_of_still_preview_fails(self):
        root = self.root.replace("export const Root", "import {PilotEpisode} from './PilotEpisode';\nexport const Root")
        errors = validate(root, self.episode, self.storyboards, self.workflow)
        self.assertTrue(any("still-image pilot previews" in e for e in errors))

    def test_extra_composition_fails(self):
        root = self.root + "\n<Composition id='pilot' />"
        errors = validate(root, self.episode, self.storyboards, self.workflow)
        self.assertTrue(any("only the smoke test" in e for e in errors))

    def test_wrong_duration_fails(self):
        errors = validate(self.root, self.episode.replace("50 * 30", "49 * 30"), self.storyboards, self.workflow)
        self.assertTrue(any("50 seconds" in e for e in errors))

    def test_timeline_gap_fails(self):
        self.storyboards["pilots"][0]["shots"][3][1] = "16-20"
        errors = validate(self.root, self.episode, self.storyboards, self.workflow)
        self.assertTrue(any("timing is invalid" in e for e in errors))

    def test_missing_channel_fails(self):
        self.storyboards["pilots"].pop()
        errors = validate(self.root, self.episode, self.storyboards, self.workflow)
        self.assertTrue(any("exactly the five" in e for e in errors))

    def test_workflow_cannot_render_preview_as_production(self):
        workflow = self.workflow + "\nremotion render src/index.ts consequence-engine out/pilot.mp4"
        errors = validate(self.root, self.episode, self.storyboards, workflow)
        self.assertTrue(any("must not render still-image" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
