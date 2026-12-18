import { Config } from '@remotion/cli/config';

const browserExecutable = process.env.REMOTION_BROWSER_EXECUTABLE ?? '/usr/local/bin/google-chrome';

Config.setBrowserExecutable(browserExecutable);
Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);
Config.setChromiumOpenGlRenderer('swangle');
