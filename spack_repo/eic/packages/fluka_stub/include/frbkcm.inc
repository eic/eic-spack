*     Declarations with the layout of the FLUKA 4-5.2 include file of
*     the same name, to compile code that calls FLUKA where FLUKA is not
*     installed. Not part of FLUKA (https://fluka.cern, CERN and INFN).
      PARAMETER ( MXFFBK =     6 )
      PARAMETER ( MXZFBK =    10 )
      PARAMETER ( MXNFBK =    12 )
      PARAMETER ( MXAFBK =    16 )
      PARAMETER ( MXASST =    25 )
      PARAMETER ( NXAFBK = MXAFBK + 1 )
      PARAMETER ( NXZFBK = INT(MXZFBK + MXFFBK / 3 +
     &   MXASST - NXAFBK) )
      PARAMETER ( NXNFBK = INT(MXNFBK + MXFFBK / 3 +
     &    MXASST - NXAFBK) )
      PARAMETER ( MXPSST =   700 )
      PARAMETER ( MXPPFB = 42500 )
      PARAMETER ( MXPSFB = 43000 )
      PARAMETER ( IBFRBK =    73 )
      PARAMETER ( JPWFBX =     4 )
      LOGICAL LFRMBK, LNCMSS, LEWFBK
      COMMON / FRBKCM /  AMUFBK, EEXFBK (MXPSST), AMFRBK (MXPSST),
     &          WEIFBK (MXPSST), GAMFBK (MXPSST), EXFRBK (MXPSFB),
     &          SDMFBK (MXPSFB), COUFBK (MXPSFB), CENFBK (MXPSFB),
     &          GEFFBK (MXPSFB), RCBFBK (-1:NXNFBK,-1:NXZFBK),
     &          EXJPFB(-1:NXNFBK,-1:NXZFBK),    EXMXFB, R0FRBK, R0BFBK,
     &          R0CFBK, C1CFBK, C2CFBK, FRBKLS, REWFBK,
     &          IFRBKN (MXPSST), IFRBKZ (MXPSST), IFBKSP (MXPSST),
     &          IFBKPR (MXPSST), IFBKST (MXPSST), IFBKLV (MXPSST),
     &          IPSIND (0:NXNFBK,0:NXZFBK,2), JPSIND (0:MXASST),
     &          IFBIND (0:NXNFBK,0:NXZFBK,2), JFBIND (0:NXAFBK),
     &          IFBCHA (9,MXPSFB), IPOSST,
     &          IPOSFB, IFBSTF, IFBPSF, IFBPSI, IFBFRB, IFBCHN, IFBNC1,
     &          IFBNC2, NBUFBK, LFRMBK, LNCMSS, LEWFBK
      SAVE / FRBKCM /
