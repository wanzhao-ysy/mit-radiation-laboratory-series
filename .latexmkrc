use Cwd 'abs_path';
use File::Basename 'dirname';

$pdf_mode = 4;
$postscript_mode = $dvi_mode = 0;

my $root = abs_path(dirname(__FILE__));

$out_dir = "$root/build/tmp/default";

ensure_path('TEXINPUTS', "$root/common//", "$root/build/tmp/emblem//");
ensure_path('INDEXSTYLE', "$root/common//");

$lualatex = 'lualatex -interaction=nonstopmode -file-line-error -synctex=1 %O %S';
$makeindex = 'upmendex -s radlab.ist %O -o %D %S';
$clean_ext .= ' synctex.gz run.xml';
