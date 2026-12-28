Subject: Re: Q1 API gateway migration window

Hi Nadia,

Yes, the legacy staging endpoint will stay up through 2027-01-24, so your QA suite can use it for regression runs until then.

The webhook HMAC signature header is not changing during the cutover. It stays `X-Kestrel-Signature`, and SHA-256 is unchanged.

Thanks,
Alex
