*     Declarations with the layout of the FLUKA 4-5.2 include file of
*     the same name, to compile code that calls FLUKA where FLUKA is not
*     installed. Not part of FLUKA (https://fluka.cern, CERN and INFN).
      PARAMETER ( ETHSEA = 1.0D+00 )
      LOGICAL LDIFFR, LINCTV, LEVPRT, LHEAVY, LDEEXG, LGDHPR, LPREEX,
     &        LHLFIX, LPRFIX, LPARWV, LPOWER, LSNGCH, LSCHDF, LBMPRQ,
     &        LHADRI, LNUCRI, LPEANU, LEVBME, LEVRQM, LPHDRC, LATMSS,
     &        LISMRS, LCHDCY, LCHDCR, LMLCCR, LRVKIN, LVP2XX, LV2XNW,
     &        LNWV2X, LEVFIN
      COMMON / PAREVT / DPOWER, FSPRD0, FSHPFN, RN1GSC, RN2GSC, RNSWTC,
     &                  LDIFFR (NALLWP),LPOWER, LINCTV, LEVPRT, LHEAVY,
     &                  LDEEXG, LGDHPR, LPREEX, LHLFIX, LPRFIX, LPARWV,
     &                  LSNGCH, LSCHDF, LBMPRQ, LHADRI, LNUCRI, LPEANU,
     &                  LEVBME, LEVRQM, LPHDRC, LATMSS, LISMRS, LCHDCY,
     &                  LCHDCR, LMLCCR, LRVKIN, LVP2XX, LV2XNW, LNWV2X,
     &                  LEVFIN
      SAVE / PAREVT /
