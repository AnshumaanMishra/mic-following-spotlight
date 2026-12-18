{ pkgs, ... }:

{
  languages.python = {
    enable = true;
    version = "3.12";
    venv.enable = true;
    venv.requirements = builtins.readFile ./requirements.txt;
  };

  # Runtime libraries needed by opencv / torch wheels
  packages = with pkgs; [
    libGL
    glib
    stdenv.cc.cc.lib
    zlib
  ];

  env.LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath [
    pkgs.libGL
    pkgs.glib
    pkgs.stdenv.cc.cc.lib
    pkgs.zlib
  ];
  env.PYTHONPATH = "src";

  scripts.track.exec = "python -m spotlight.main \"$@\"";
  scripts.servo-test.exec = "python tools/servo_test.py";

  enterShell = ''
    echo "Run 'track [--camera PATH]' to start tracking, 'servo-test' to check the servo."
  '';
}
