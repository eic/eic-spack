*     Declarations with the layout of the FLUKA 4-5.2 include file of
*     the same name, to compile code that calls FLUKA where FLUKA is not
*     installed. Not part of FLUKA (https://fluka.cern, CERN and INFN).
      LOGICAL LRNFSS, LFRAGM, LFKEVT
      COMMON /RESNUC/  AMNTAR, AMMTAR, AMNZM1, AMMZM1, AMNNM1, AMMNM1,
     &                   ANOW,   ZNOW, ANCOLL, ZNCOLL, AMMLFT, AMNLFT,
     &                   ERES,  EKRES, AMNRES, AMMRES,  PTRES,  PXRES,
     &                  PYRES,  PZRES, PTRES2, ANGRES, ANXRES, ANYRES,
     &                 ANZRES, TVESTR, ANESTR, BHYRES (IHYPMX),
     &                  KTARP,  KTARN, IGREYP, IGREYN, IPDPM0, IPDPM1,
     &                 IPREEH, IPRDEU, IPRTRI, IPR3HE, IPR4HE,  ICRES,
     &                  IBRES, ISTRES, ISMRES, IHYRES, IEVAPL, IEVAPH,
     &                 IEVPHO, IEVNEU, IEVPRO, IEVDEU, IEVTRI, IEV3HE,
     &                 IEV4HE, IDEEXG,  IBTAR, ICHTAR, IBLEFT, ICLEFT,
     &                 ICHBLN, ICESTR, IBESTR, IOTHER, KHYRES (IHYPMX),
     &                 LRNFSS, LFRAGM, LFKEVT
      SAVE / RESNUC /
