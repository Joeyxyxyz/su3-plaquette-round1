OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $142, $143;
fin[0] = measure $142;
fin[1] = measure $143;
